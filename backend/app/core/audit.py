from typing import Any, Dict, Optional
from sqlalchemy.orm import Session
from app.models.entities import AuditLog, User

SENSITIVE_KEYS = {"password", "hashed_password", "api_key", "gemini_api_key", "token", "secret", "smtp_password"}


def _scrub(data: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    if not isinstance(data, dict):
        return data
    cleaned: Dict[str, Any] = {}
    for k, v in data.items():
        if k.lower() in SENSITIVE_KEYS:
            cleaned[k] = "[REDACTED]"
        elif isinstance(v, dict):
            cleaned[k] = _scrub(v)
        else:
            cleaned[k] = v
    return cleaned


def log_audit_event(
    db: Session,
    action: str,
    resource_type: str,
    resource_id: Optional[str] = None,
    actor: Optional[User] = None,
    ip_address: Optional[str] = None,
    details: Optional[Dict[str, Any]] = None,
) -> AuditLog:
    entry = AuditLog(
        actor_id=actor.id if actor else None,
        actor_email=actor.email if actor else "system",
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        ip_address=ip_address,
        details_json=_scrub(details),
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry
