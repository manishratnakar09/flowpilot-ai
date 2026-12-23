import smtplib
from email.message import EmailMessage
from typing import Dict
from app.config import get_settings


def dispatch_approved_email(recipient: str, subject: str, body: str, approval_verified: bool) -> Dict[str, str]:
    """Send an email strictly AFTER Human-in-the-Loop approval is verified in PostgreSQL.

    When SMTP_ENABLED is false, records safely as 'smtp_disabled_logged' instead of sending externally.
    """
    if not approval_verified:
        raise PermissionError("Blocked unauthorized email dispatch: Human-in-the-Loop approval not verified.")

    settings = get_settings()
    if not settings.SMTP_ENABLED:
        return {
            "status": "smtp_disabled_logged",
            "detail": (
                "Approval verified. Email finalized and logged safely; external SMTP sending is disabled "
                "(set SMTP_ENABLED=true with SMTP credentials in .env to deliver live emails)."
            ),
        }

    if not all([settings.SMTP_HOST, settings.SMTP_USERNAME, settings.SMTP_PASSWORD, settings.SMTP_FROM_EMAIL]):
        raise RuntimeError("SMTP_ENABLED is true, but SMTP host/credentials are incomplete in environment config.")

    msg = EmailMessage()
    msg["From"] = settings.SMTP_FROM_EMAIL
    msg["To"] = recipient
    msg["Subject"] = subject
    msg.set_content(body)

    with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=15) as server:
        server.starttls()
        server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
        server.send_message(msg)

    return {
        "status": "sent",
        "detail": f"Email delivered successfully to {recipient} via {settings.SMTP_HOST}.",
    }
