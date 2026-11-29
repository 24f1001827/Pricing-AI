"""
Jinja2 HTML renderer & SMTP sender for scheduled/ad-hoc reports.
"""
from __future__ import annotations

from email.message import EmailMessage
from pathlib import Path
import smtplib
from typing import Any, Optional

from jinja2 import Environment, FileSystemLoader, select_autoescape

from core.config import (
    EMAIL_NOTIFICATIONS_ENABLED,
    SMTP_FROM_EMAIL,
    SMTP_HOST,
    SMTP_PASSWORD,
    SMTP_PORT,
    SMTP_USE_TLS,
    SMTP_USER,
)
from core.logger import get_logger

logger = get_logger(__name__)

_TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"
_jinja_env = Environment(
    loader=FileSystemLoader(str(_TEMPLATES_DIR)),
    autoescape=select_autoescape(["html", "xml"]),
)


def render_html(
    report_data: dict[str, Any],
    period_label: str,
    unsubscribe_url: Optional[str] = None,
) -> str:
    """Render the table-based inline-CSS HTML report email."""
    template = _jinja_env.get_template("report_email.html")
    return template.render(
        report=report_data,
        period_label=period_label,
        unsubscribe_url=unsubscribe_url,
    )


def send_report_email(
    recipients: list[str],
    subject: str,
    html_body: str,
    pdf_bytes: Optional[bytes] = None,
    pdf_filename: str = "pricing_report.pdf",
) -> None:
    """
    Send an HTML report email (with optional PDF attachment) via SMTP.
    Raises RuntimeError if SMTP is not configured or delivery fails so callers
    can record the error in ReportRun.
    """
    if not recipients:
        raise ValueError("At least one recipient email is required")
    if not EMAIL_NOTIFICATIONS_ENABLED or not SMTP_HOST:
        raise RuntimeError(
            "SMTP is not configured (set SMTP_HOST and EMAIL_NOTIFICATIONS_ENABLED=true)"
        )

    msg = EmailMessage()
    msg["From"] = SMTP_FROM_EMAIL
    msg["To"] = ", ".join(recipients)
    msg["Subject"] = subject
    msg.set_content("Your email client does not support HTML. Please view the attached report or open the app.")
    msg.add_alternative(html_body, subtype="html")

    if pdf_bytes:
        msg.add_attachment(
            pdf_bytes,
            maintype="application",
            subtype="pdf",
            filename=pdf_filename,
        )

    with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=15) as server:
        if SMTP_USE_TLS:
            server.starttls()
        if SMTP_USER and SMTP_PASSWORD:
            server.login(SMTP_USER, SMTP_PASSWORD)
        server.send_message(msg)

    logger.info(f"Sent report email '{subject}' to {len(recipients)} recipient(s)")
