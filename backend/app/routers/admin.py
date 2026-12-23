from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config import get_settings
from app.core.security import get_current_user, require_roles
from app.database import get_db
from app.models.entities import AuditLog, User

router = APIRouter(tags=["System & Security"])


@router.get("/health")
def health_check(db: Session = Depends(get_db)):
    settings = get_settings()
    db_ok = True
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        db_ok = False
    return {
        "status": "ok" if db_ok else "degraded",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
        "database_connected": db_ok,
        "gemini_configured": settings.gemini_configured,
        "gemini_model": settings.GEMINI_MODEL,
        "smtp_enabled": settings.SMTP_ENABLED,
    }


@router.get("/admin/audit-logs")
def get_audit_logs(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(AuditLog)
    if current_user.role != "admin":
        q = q.filter(AuditLog.actor_id == current_user.id)
    logs = q.order_by(AuditLog.created_at.desc()).limit(100).all()
    return [
        {
            "id": l.id,
            "actor_email": l.actor_email,
            "action": l.action,
            "resource_type": l.resource_type,
            "resource_id": l.resource_id,
            "ip_address": l.ip_address,
            "details": l.details_json,
            "created_at": l.created_at,
        }
        for l in logs
    ]


@router.get("/admin/users")
def list_users(
    _admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    users = db.query(User).order_by(User.created_at.desc()).all()
    return [
        {
            "id": u.id,
            "full_name": u.full_name,
            "email": u.email,
            "role": u.role,
            "organization": u.organization,
            "is_active": u.is_active,
            "created_at": u.created_at,
        }
        for u in users
    ]
