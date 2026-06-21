"""
Notification service — email + in-app notifications.
In-app notifications are stored in DB; emails sent via SMTP.
"""
import asyncio
import smtplib
import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from app.config import get_settings

settings = get_settings()
logger = logging.getLogger("academicode.notifications")


def _build_message(to: str, subject: str, body_html: str) -> MIMEMultipart:
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = f"{settings.email_from_name} <{settings.email_from}>"
    msg["To"] = to
    msg.attach(MIMEText(body_html, "html"))
    return msg


async def send_email(to: str, subject: str, body_html: str) -> None:
    """Fire-and-forget email via SMTP. Logs failure but does not raise."""
    if not settings.smtp_user:
        logger.warning("SMTP not configured; skipping email to %s", to)
        return
    try:
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, _send_sync, to, subject, body_html)
    except Exception as exc:
        logger.error("Email send failed to %s: %s", to, exc)


def _send_sync(to: str, subject: str, body_html: str) -> None:
    msg = _build_message(to, subject, body_html)
    with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as server:
        server.ehlo()
        server.starttls()
        server.login(settings.smtp_user, settings.smtp_password)
        server.sendmail(settings.email_from, [to], msg.as_string())


async def send_verification_email(to: str, name: str, token: str) -> None:
    url = f"https://academicode.app/verify-email?token={token}"
    await send_email(
        to=to,
        subject="Verify your AcademiCode account",
        body_html=f"""
            <p>Hi {name},</p>
            <p>Please verify your email address to activate your AcademiCode account:</p>
            <p><a href="{url}" style="background:#2563eb;color:white;padding:10px 20px;text-decoration:none;border-radius:4px;">Verify Email</a></p>
            <p>This link expires in 24 hours.</p>
        """,
    )


async def send_grade_release_email(to: str, name: str, course_name: str, assignment_title: str) -> None:
    await send_email(
        to=to,
        subject=f"Grades released: {assignment_title}",
        body_html=f"""
            <p>Hi {name},</p>
            <p>Your grades for <strong>{assignment_title}</strong> in <strong>{course_name}</strong> have been released.</p>
            <p>Log in to AcademiCode to view your feedback and score.</p>
        """,
    )


async def send_exam_reminder_email(to: str, name: str, exam_title: str, starts_at: str) -> None:
    await send_email(
        to=to,
        subject=f"Exam reminder: {exam_title}",
        body_html=f"""
            <p>Hi {name},</p>
            <p>This is a reminder that <strong>{exam_title}</strong> starts at <strong>{starts_at}</strong>.</p>
            <p>Make sure you are logged in and ready before the exam begins.</p>
        """,
    )
