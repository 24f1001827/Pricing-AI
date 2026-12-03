from __future__ import annotations

from datetime import datetime, timedelta
import re
from typing import Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import HTMLResponse, Response
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from core.config import FRONTEND_URL
from core.database import get_db
from core.database_models import ReportRun, ReportSchedule, User
from core.dependencies import get_current_user, get_workspace_id, is_employee, require_roles
from core.logger import get_logger
from services.report_email import render_html, send_report_email
from services.report_pdf import build_pdf
from services.reports import build_report

logger = get_logger(__name__)
router = APIRouter()

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_VALID_SECTIONS = {"kpis", "trend", "top_products", "inventory", "ab_tests", "anomalies"}
_DEFAULT_SECTIONS = ["kpis", "trend", "top_products", "inventory", "ab_tests", "anomalies"]


def _validate_recipients(recipients: list[str]) -> list[str]:
    cleaned = [r.strip() for r in recipients if r and r.strip()]
    if not cleaned:
        raise HTTPException(status_code=400, detail="At least one recipient email is required")
    if len(cleaned) > 10:
        raise HTTPException(status_code=400, detail="Maximum 10 recipients allowed per schedule")
    for addr in cleaned:
        if not _EMAIL_RE.match(addr):
            raise HTTPException(status_code=400, detail=f"Invalid email address: {addr}")
    return cleaned


def _validate_sections(sections: Optional[list[str]]) -> list[str]:
    if not sections:
        return list(_DEFAULT_SECTIONS)
    valid = [s for s in sections if s in _VALID_SECTIONS]
    return valid or list(_DEFAULT_SECTIONS)


def _default_period(frequency: str = "weekly") -> tuple[str, str]:
    today = datetime.utcnow().date()
    end_date = (today - timedelta(days=1)).strftime("%Y-%m-%d")
    if frequency == "daily":
        start_date = end_date
    elif frequency == "monthly":
        start_date = (today - timedelta(days=30)).strftime("%Y-%m-%d")
    else:
        start_date = (today - timedelta(days=7)).strftime("%Y-%m-%d")
    return start_date, end_date


class ScheduleCreateRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    frequency: str = Field(default="weekly", pattern="^(daily|weekly|monthly)$")
    day_of_week: Optional[int] = Field(default=0, ge=0, le=6)
    day_of_month: Optional[int] = Field(default=1, ge=1, le=28)
    send_time: str = Field(default="09:00", pattern=r"^\d{2}:\d{2}$")
    timezone: str = Field(default="Asia/Kolkata", min_length=1, max_length=64)
    recipients: list[str]
    sections: list[str] = Field(default_factory=lambda: list(_DEFAULT_SECTIONS))
    attach_pdf: bool = True
    is_active: bool = True


class ScheduleUpdateRequest(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=120)
    frequency: Optional[str] = Field(default=None, pattern="^(daily|weekly|monthly)$")
    day_of_week: Optional[int] = Field(default=None, ge=0, le=6)
    day_of_month: Optional[int] = Field(default=None, ge=1, le=28)
    send_time: Optional[str] = Field(default=None, pattern=r"^\d{2}:\d{2}$")
    timezone: Optional[str] = Field(default=None, min_length=1, max_length=64)
    recipients: Optional[list[str]] = None
    sections: Optional[list[str]] = None
    attach_pdf: Optional[bool] = None
    is_active: Optional[bool] = None


class SendNowRequest(BaseModel):
    schedule_id: Optional[int] = None
    period_start: Optional[str] = None
    period_end: Optional[str] = None
    recipients: Optional[list[str]] = None
    sections: Optional[list[str]] = None
    attach_pdf: bool = True


def _serialize_schedule(s: ReportSchedule) -> dict:
    return {
        "id": s.id,
        "name": s.name,
        "frequency": s.frequency,
        "day_of_week": s.day_of_week,
        "day_of_month": s.day_of_month,
        "send_time": s.send_time,
        "timezone": s.timezone,
        "recipients": s.recipients or [],
        "sections": s.sections or list(_DEFAULT_SECTIONS),
        "attach_pdf": s.attach_pdf,
        "is_active": s.is_active,
        "last_run_at": s.last_run_at.isoformat() if s.last_run_at else None,
        "created_at": s.created_at.isoformat() if s.created_at else None,
    }


def _serialize_run(r: ReportRun) -> dict:
    return {
        "id": r.id,
        "schedule_id": r.schedule_id,
        "period_start": r.period_start,
        "period_end": r.period_end,
        "trigger": r.trigger,
        "status": r.status,
        "recipients": r.recipients or [],
        "error": r.error,
        "created_at": r.created_at.isoformat() if r.created_at else None,
    }


def send_report(
    user_id: int,
    db: Session,
    period_start: str,
    period_end: str,
    recipients: list[str],
    sections: Optional[list[str]] = None,
    attach_pdf: bool = True,
    schedule: Optional[ReportSchedule] = None,
    trigger: str = "manual",
) -> ReportRun:
    """Shared pipeline: build report -> render HTML -> build PDF -> send email -> record ReportRun."""
    report_data = build_report(user_id, db, period_start, period_end, sections)
    period_label = f"{period_start} to {period_end}"
    unsub_url = None
    if schedule and schedule.unsubscribe_token:
        unsub_url = f"{FRONTEND_URL.rstrip('/')}/api/reports/unsubscribe/{schedule.unsubscribe_token}"

    html_body = render_html(report_data, period_label, unsubscribe_url=unsub_url)
    pdf_bytes = build_pdf(report_data, period_label) if attach_pdf else None

    status = "sent"
    error_msg = None
    try:
        title_prefix = schedule.name if schedule else "Pricing Intelligence Report"
        subject = f"[{title_prefix}] {period_label}"
        send_report_email(
            recipients=recipients,
            subject=subject,
            html_body=html_body,
            pdf_bytes=pdf_bytes,
            pdf_filename=f"pricing_report_{period_end}.pdf",
        )
    except Exception as exc:
        status = "failed"
        error_msg = str(exc)
        logger.warning(f"Report delivery failed for user {user_id}: {exc}")

    # Avoid violating uq_schedule_period_end on manual re-sends
    run_schedule_id = schedule.id if schedule else None
    if run_schedule_id is not None:
        existing = (
            db.query(ReportRun)
            .filter(ReportRun.schedule_id == run_schedule_id, ReportRun.period_end == period_end)
            .first()
        )
        if existing:
            run_schedule_id = None

    run = ReportRun(
        schedule_id=run_schedule_id,
        user_id=user_id,
        period_start=period_start,
        period_end=period_end,
        trigger=trigger,
        status=status,
        recipients=recipients,
        error=error_msg,
    )
    db.add(run)
    if schedule and status == "sent":
        schedule.last_run_at = datetime.utcnow()
    db.commit()
    db.refresh(run)
    return run


@router.get("/schedules")
def list_schedules(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("owner", "admin")),
):
    ws_id = get_workspace_id(current_user)
    rows = (
        db.query(ReportSchedule)
        .filter(ReportSchedule.user_id == ws_id)
        .order_by(ReportSchedule.created_at.desc())
        .all()
    )
    return {"schedules": [_serialize_schedule(s) for s in rows]}


@router.post("/schedules")
def create_schedule(
    body: ScheduleCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("owner", "admin")),
):
    ws_id = get_workspace_id(current_user)
    recipients = _validate_recipients(body.recipients)
    sections = _validate_sections(body.sections)
    sched = ReportSchedule(
        user_id=ws_id,
        name=body.name.strip(),
        frequency=body.frequency,
        day_of_week=body.day_of_week,
        day_of_month=body.day_of_month,
        send_time=body.send_time,
        timezone=body.timezone,
        recipients=recipients,
        sections=sections,
        attach_pdf=body.attach_pdf,
        is_active=body.is_active,
        unsubscribe_token=uuid.uuid4().hex,
    )
    db.add(sched)
    db.commit()
    db.refresh(sched)
    return _serialize_schedule(sched)


@router.put("/schedules/{schedule_id}")
def update_schedule(
    schedule_id: int,
    body: ScheduleUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("owner", "admin")),
):
    ws_id = get_workspace_id(current_user)
    sched = (
        db.query(ReportSchedule)
        .filter(ReportSchedule.id == schedule_id, ReportSchedule.user_id == ws_id)
        .first()
    )
    if not sched:
        raise HTTPException(status_code=404, detail="Report schedule not found")

    if body.name is not None:
        sched.name = body.name.strip()
    if body.frequency is not None:
        sched.frequency = body.frequency
    if body.day_of_week is not None:
        sched.day_of_week = body.day_of_week
    if body.day_of_month is not None:
        sched.day_of_month = body.day_of_month
    if body.send_time is not None:
        sched.send_time = body.send_time
    if body.timezone is not None:
        sched.timezone = body.timezone
    if body.recipients is not None:
        sched.recipients = _validate_recipients(body.recipients)
    if body.sections is not None:
        sched.sections = _validate_sections(body.sections)
    if body.attach_pdf is not None:
        sched.attach_pdf = body.attach_pdf
    if body.is_active is not None:
        sched.is_active = body.is_active

    db.commit()
    db.refresh(sched)
    return _serialize_schedule(sched)


@router.delete("/schedules/{schedule_id}")
def delete_schedule(
    schedule_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("owner", "admin")),
):
    ws_id = get_workspace_id(current_user)
    sched = (
        db.query(ReportSchedule)
        .filter(ReportSchedule.id == schedule_id, ReportSchedule.user_id == ws_id)
        .first()
    )
    if not sched:
        raise HTTPException(status_code=404, detail="Report schedule not found")
    db.delete(sched)
    db.commit()
    return {"deleted": True, "id": schedule_id}


@router.get("/schedules/{schedule_id}/runs")
def list_schedule_runs(
    schedule_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("owner", "admin")),
):
    ws_id = get_workspace_id(current_user)
    sched = (
        db.query(ReportSchedule)
        .filter(ReportSchedule.id == schedule_id, ReportSchedule.user_id == ws_id)
        .first()
    )
    if not sched:
        raise HTTPException(status_code=404, detail="Report schedule not found")
    runs = (
        db.query(ReportRun)
        .filter(ReportRun.user_id == ws_id, ReportRun.schedule_id == schedule_id)
        .order_by(ReportRun.created_at.desc())
        .limit(50)
        .all()
    )
    return {"runs": [_serialize_run(r) for r in runs]}


@router.get("/runs")
def list_all_runs(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ws_id = get_workspace_id(current_user)
    runs = (
        db.query(ReportRun)
        .filter(ReportRun.user_id == ws_id)
        .order_by(ReportRun.created_at.desc())
        .limit(50)
        .all()
    )
    return {"runs": [_serialize_run(r) for r in runs]}


@router.get("/preview")
def preview_report(
    period_start: Optional[str] = Query(default=None),
    period_end: Optional[str] = Query(default=None),
    sections: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not period_start or not period_end:
        default_start, default_end = _default_period("weekly")
        period_start = period_start or default_start
        period_end = period_end or default_end

    section_list = _validate_sections(sections.split(",") if sections else None)
    return build_report(
        get_workspace_id(current_user),
        db,
        period_start,
        period_end,
        section_list,
        hide_financials=is_employee(current_user),
    )


@router.get("/preview/pdf")
def download_preview_pdf(
    period_start: Optional[str] = Query(default=None),
    period_end: Optional[str] = Query(default=None),
    sections: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not period_start or not period_end:
        default_start, default_end = _default_period("weekly")
        period_start = period_start or default_start
        period_end = period_end or default_end

    section_list = _validate_sections(sections.split(",") if sections else None)
    report_data = build_report(
        get_workspace_id(current_user),
        db,
        period_start,
        period_end,
        section_list,
        hide_financials=is_employee(current_user),
    )
    pdf_bytes = build_pdf(report_data, f"{period_start} to {period_end}")
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="pricing_report_{period_end}.pdf"'},
    )


@router.post("/send-now")
def send_report_now(
    body: SendNowRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("owner", "admin")),
):
    ws_id = get_workspace_id(current_user)
    schedule = None
    if body.schedule_id is not None:
        schedule = (
            db.query(ReportSchedule)
            .filter(ReportSchedule.id == body.schedule_id, ReportSchedule.user_id == ws_id)
            .first()
        )
        if not schedule:
            raise HTTPException(status_code=404, detail="Report schedule not found")

    recipients = _validate_recipients(
        body.recipients
        if body.recipients is not None
        else (schedule.recipients if schedule else [current_user.email])
    )
    sections = _validate_sections(
        body.sections
        if body.sections is not None
        else (schedule.sections if schedule else None)
    )
    freq = schedule.frequency if schedule else "weekly"
    default_start, default_end = _default_period(freq)
    period_start = body.period_start or default_start
    period_end = body.period_end or default_end
    attach_pdf = schedule.attach_pdf if (schedule and body.schedule_id is not None) else body.attach_pdf

    run = send_report(
        user_id=ws_id,
        db=db,
        period_start=period_start,
        period_end=period_end,
        recipients=recipients,
        sections=sections,
        attach_pdf=attach_pdf,
        schedule=schedule,
        trigger="manual",
    )
    return _serialize_run(run)


@router.get("/{run_id}/pdf")
def download_run_pdf(
    run_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ws_id = get_workspace_id(current_user)
    run = (
        db.query(ReportRun)
        .filter(ReportRun.id == run_id, ReportRun.user_id == ws_id)
        .first()
    )
    if not run:
        raise HTTPException(status_code=404, detail="Report run not found")

    sections = None
    if run.schedule_id:
        sched = db.query(ReportSchedule).filter(ReportSchedule.id == run.schedule_id).first()
        if sched:
            sections = sched.sections

    report_data = build_report(
        ws_id,
        db,
        run.period_start,
        run.period_end,
        sections,
        hide_financials=is_employee(current_user),
    )
    pdf_bytes = build_pdf(report_data, f"{run.period_start} to {run.period_end}")
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="pricing_report_{run.period_end}.pdf"'},
    )


@router.get("/unsubscribe/{token}", response_class=HTMLResponse)
def unsubscribe_schedule(token: str, db: Session = Depends(get_db)):
    sched = db.query(ReportSchedule).filter(ReportSchedule.unsubscribe_token == token).first()
    if not sched:
        raise HTTPException(status_code=404, detail="Invalid unsubscribe token")
    sched.is_active = False
    db.commit()
    return HTMLResponse(
        content=(
            "<html><body style='font-family:sans-serif;padding:40px;text-align:center;'>"
            "<h2>Unsubscribed</h2>"
            f"<p>You have been unsubscribed from report schedule <strong>{sched.name}</strong>.</p>"
            "</body></html>"
        )
    )
