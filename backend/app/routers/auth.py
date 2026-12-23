from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.config import get_settings
from app.core.audit import log_audit_event
from app.core.rate_limit import limiter
from app.core.security import create_access_token, get_current_user, hash_password, verify_password
from app.database import get_db
from app.models.entities import User, WorkflowDefinition
from app.schemas.api_schemas import AuthTokenResponse, LoginRequest, RegisterRequest, UserResponse

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _seed_default_workflow_template(db: Session, user: User) -> None:
    """Seed the flagship Sales Analysis & Executive Email workflow template for new users."""
    existing = db.query(WorkflowDefinition).filter(WorkflowDefinition.owner_id == user.id).first()
    if existing:
        return
    default_nodes = [
        {"id": "n1", "type": "orchestrator", "label": "Orchestrator Agent", "x": 40, "y": 140},
        {"id": "n2", "type": "research", "label": "Research Agent", "x": 240, "y": 140},
        {"id": "n3", "type": "data_analysis", "label": "Data Analysis Agent", "x": 440, "y": 60},
        {"id": "n4", "type": "planning", "label": "Planning Agent", "x": 440, "y": 220},
        {"id": "n5", "type": "communication", "label": "Communication Agent", "x": 650, "y": 140},
        {"id": "n6", "type": "monitoring", "label": "Monitoring Agent", "x": 850, "y": 140},
        {"id": "n7", "type": "human_approval", "label": "Human Approval Gate", "x": 1040, "y": 140},
        {"id": "n8", "type": "execution", "label": "Execution Agent", "x": 1240, "y": 140},
    ]
    default_edges = [
        {"source": "n1", "target": "n2"},
        {"source": "n2", "target": "n3"},
        {"source": "n3", "target": "n4"},
        {"source": "n4", "target": "n5"},
        {"source": "n5", "target": "n6"},
        {"source": "n6", "target": "n7"},
        {"source": "n7", "target": "n8"},
    ]
    tpl = WorkflowDefinition(
        owner_id=user.id,
        name="Sales Report → Executive Email Automation",
        description="End-to-end 7-agent pipeline with Pandas analysis, strategy planning, email drafting, monitoring, and HITL approval.",
        nodes_json=default_nodes,
        edges_json=default_edges,
        is_template=True,
    )
    db.add(tpl)
    db.commit()


@router.post("/register", response_model=AuthTokenResponse, status_code=status.HTTP_201_CREATED)
@limiter.limit("10/minute")
def register(request: Request, payload: RegisterRequest, db: Session = Depends(get_db)):
    email = payload.email.lower().strip()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="An account with this email already exists.")

    # Security rule: prevent self-escalation to admin if users already exist
    user_count = db.query(User).count()
    assigned_role = "admin" if user_count == 0 else (payload.role if payload.role != "admin" else "analyst")

    user = User(
        full_name=payload.full_name.strip(),
        email=email,
        hashed_password=hash_password(payload.password),
        role=assigned_role,
        organization=payload.organization,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    _seed_default_workflow_template(db, user)

    settings = get_settings()
    token = create_access_token(user.id, user.email, user.role)
    log_audit_event(
        db,
        action="user.register",
        resource_type="user",
        resource_id=user.id,
        actor=user,
        ip_address=request.client.host if request.client else None,
        details={"role": assigned_role},
    )
    return AuthTokenResponse(
        access_token=token,
        expires_in_minutes=settings.JWT_EXPIRE_MINUTES,
        user=UserResponse.model_validate(user),
    )


@router.post("/login", response_model=AuthTokenResponse)
@limiter.limit("15/minute")
def login(request: Request, payload: LoginRequest, db: Session = Depends(get_db)):
    email = payload.email.lower().strip()
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        log_audit_event(
            db,
            action="user.login_failed",
            resource_type="user",
            ip_address=request.client.host if request.client else None,
            details={"email": email},
        )
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password.")

    settings = get_settings()
    token = create_access_token(user.id, user.email, user.role)
    log_audit_event(
        db,
        action="user.login",
        resource_type="user",
        resource_id=user.id,
        actor=user,
        ip_address=request.client.host if request.client else None,
    )
    return AuthTokenResponse(
        access_token=token,
        expires_in_minutes=settings.JWT_EXPIRE_MINUTES,
        user=UserResponse.model_validate(user),
    )


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return UserResponse.model_validate(current_user)
