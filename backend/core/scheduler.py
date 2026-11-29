from datetime import datetime, timedelta
import uuid

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from sqlalchemy import text

from core.config import DATABASE_URL, SCHEDULER_TIMEZONE
from core.database import SessionLocal
from core.database_models import (
    BusinessCalendar,
    DailyEvaluation,
    Order,
    OrderLineItem,
    Prediction,
    TrainingJob,
    User,
)
from core.logger import get_logger

logger = get_logger(__name__)
scheduler = BackgroundScheduler()


def _acquire_scheduler_lock(db) -> bool:
    """Ensure only one scheduler instance runs the nightly evaluation on Postgres."""
    if not DATABASE_URL.startswith("postgres"):
        return True
    return bool(db.execute(text("SELECT pg_try_advisory_lock(827164)")).scalar())


def _release_scheduler_lock(db) -> None:
    if DATABASE_URL.startswith("postgres"):
        db.execute(text("SELECT pg_advisory_unlock(827164)"))


def nightly_evaluation():
    logger.info("Running nightly evaluation")
    db = SessionLocal()
    try:
        if not _acquire_scheduler_lock(db):
            logger.warning("Nightly evaluation skipped because another scheduler holds the lock")
            return
        from api.training import recover_stale_jobs

        recover_stale_jobs(db)
        yesterday = (datetime.utcnow() - timedelta(days=1)).strftime("%Y-%m-%d")
        for user in db.query(User).all():
            try:
                _evaluate_user(user, yesterday, db)
            except Exception as e:
                logger.error(f"Evaluation failed for user {user.id}: {e}")
    finally:
        _release_scheduler_lock(db)
        db.close()


def _evaluate_user(user, date_str: str, db):
    from api.training import check_retrain_triggers

    calendar = (
        db.query(BusinessCalendar)
        .filter(BusinessCalendar.user_id == user.id, BusinessCalendar.date == date_str)
        .first()
    )

    if calendar and calendar.is_closed:
        db.add(DailyEvaluation(user_id=user.id, date=date_str, training_job_id="N/A", skipped=True))
        db.commit()
        return

    evaluation_date = datetime.strptime(date_str, "%Y-%m-%d")
    forecast_start = evaluation_date - timedelta(days=1)
    latest = (
        db.query(Prediction)
        .filter(
            Prediction.user_id == user.id,
            Prediction.created_at >= forecast_start,
            Prediction.created_at < evaluation_date,
        )
        .order_by(Prediction.created_at.desc())
        .first()
    )
    if not latest or not latest.demand_forecast:
        return

    orders = db.query(Order).filter(Order.user_id == user.id, Order.date == date_str).all()
    if not orders:
        return

    items = (
        db.query(OrderLineItem)
        .filter(
            OrderLineItem.user_id == user.id,
            OrderLineItem.order_id.in_([o.order_id for o in orders]),
        )
        .all()
    )
    actual_units = sum(i.quantity for i in items)
    predicted_units = latest.demand_forecast.get("total", {}).get("day1")
    error = (
        round(abs(actual_units - predicted_units) / max(actual_units, 1), 4)
        if predicted_units is not None
        else None
    )

    db.add(
        DailyEvaluation(
            user_id=user.id,
            date=date_str,
            training_job_id=latest.training_job_id,
            predicted_units=predicted_units,
            actual_units=actual_units,
            error=error,
            skipped=False,
        )
    )
    db.commit()

    triggers = check_retrain_triggers(user.id, db, persist=True)
    from core.notifications import evaluate_inventory_notifications

    evaluate_inventory_notifications(user.id, db)
    if triggers["should_retrain"]:
        active_job = (
            db.query(TrainingJob)
            .filter(TrainingJob.user_id == user.id, TrainingJob.status.in_(["pending", "training"]))
            .first()
        )
        if active_job:
            logger.info(f"Auto-retraining skipped for user {user.id}; job {active_job.unique_id} is already active")
            return
        logger.info(f"Auto-retraining for user {user.id}: {triggers['triggers']}")
        unique_id = str(uuid.uuid4())
        job = TrainingJob(
            user_id=user.id,
            unique_id=unique_id,
            status="pending",
            trigger=",".join(triggers["triggers"]),
        )
        db.add(job)
        db.commit()
        from core.job_queue import enqueue_training_job

        enqueue_training_job(
            user_id=user.id,
            unique_id=unique_id,
            optimization_objective=user.optimization_objective or "revenue",
        )


def _is_schedule_due(sched, now_utc: datetime) -> bool:
    """Return True if an active ReportSchedule is due to run in its configured timezone."""
    try:
        from zoneinfo import ZoneInfo

        tz = ZoneInfo(sched.timezone or SCHEDULER_TIMEZONE)
    except Exception:
        tz = None

    local_now = now_utc.replace(tzinfo=None)
    if tz is not None:
        from datetime import timezone as dt_tz

        local_now = now_utc.replace(tzinfo=dt_tz.utc).astimezone(tz)

    try:
        hh, mm = [int(x) for x in (sched.send_time or "09:00").split(":")]
    except Exception:
        hh, mm = 9, 0

    scheduled_today = local_now.replace(hour=hh, minute=mm, second=0, microsecond=0)
    if local_now < scheduled_today:
        return False

    if sched.frequency == "weekly":
        if sched.day_of_week is not None and local_now.weekday() != sched.day_of_week:
            return False
    elif sched.frequency == "monthly":
        if sched.day_of_month is not None and local_now.day != sched.day_of_month:
            return False

    if sched.last_run_at:
        last_local = sched.last_run_at
        if tz is not None:
            from datetime import timezone as dt_tz

            last_local = sched.last_run_at.replace(tzinfo=dt_tz.utc).astimezone(tz)
        if last_local.date() == local_now.date():
            return False

    return True


def run_due_reports():
    """Poll active ReportSchedule rows every 15 minutes and send any due reports."""
    from core.database_models import ReportRun, ReportSchedule
    from api.reports import _default_period, send_report

    db = SessionLocal()
    try:
        if not _acquire_scheduler_lock(db):
            return
        now_utc = datetime.utcnow()
        schedules = db.query(ReportSchedule).filter(ReportSchedule.is_active == True).all()
        for sched in schedules:
            try:
                if not _is_schedule_due(sched, now_utc):
                    continue
                period_start, period_end = _default_period(sched.frequency)
                existing = (
                    db.query(ReportRun)
                    .filter(
                        ReportRun.schedule_id == sched.id,
                        ReportRun.period_end == period_end,
                    )
                    .first()
                )
                if existing:
                    continue
                send_report(
                    user_id=sched.user_id,
                    db=db,
                    period_start=period_start,
                    period_end=period_end,
                    recipients=sched.recipients or [],
                    sections=sched.sections,
                    attach_pdf=sched.attach_pdf,
                    schedule=sched,
                    trigger="scheduled",
                )
            except Exception as exc:
                logger.error(f"Scheduled report {sched.id} failed: {exc}")
    finally:
        _release_scheduler_lock(db)
        db.close()


def start_scheduler():
    scheduler.add_job(
        nightly_evaluation,
        CronTrigger(hour=23, minute=30, timezone=SCHEDULER_TIMEZONE),
        id="nightly",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
        misfire_grace_time=3600,
    )
    scheduler.add_job(
        run_due_reports,
        "interval",
        minutes=15,
        id="reports",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
        misfire_grace_time=900,
    )
    scheduler.start()
    logger.info(f"Scheduler started in timezone {SCHEDULER_TIMEZONE}")


def stop_scheduler():
    if scheduler.running:
        scheduler.shutdown()
