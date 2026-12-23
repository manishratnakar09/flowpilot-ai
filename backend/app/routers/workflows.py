import asyncio
import json
from typing import List
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.config import get_settings
from app.core.audit import log_audit_event
from app.core.rate_limit import limiter
from app.core.security import get_current_user
from app.database import SessionLocal, get_db
from app.models.entities import (
    ApprovalRequest, Document, ExecutionLog, User, WorkflowDefinition, WorkflowRun
)
from app.orchestration.runner import execute_workflow_run
from app.schemas.api_schemas import (
    WorkflowDefinitionCreate, WorkflowDefinitionResponse, WorkflowRunRequest
)

router = APIRouter(prefix="/workflows", tags=["Workflows & Orchestration"])


def _run_in_background(run_id: str) -> None:
    db = SessionLocal()
    try:
        execute_workflow_run(db, run_id)
    except Exception:
        # Errors are already persisted on WorkflowRun & ExecutionLog by execute_workflow_run
        pass
    finally:
        db.close()


# ---- Workflow Builder Definitions ----
@router.get("/definitions", response_model=List[WorkflowDefinitionResponse])
def list_workflow_definitions(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = (
        db.query(WorkflowDefinition)
        .filter(WorkflowDefinition.owner_id == current_user.id)
        .order_by(WorkflowDefinition.updated_at.desc())
        .all()
    )
    return [WorkflowDefinitionResponse.model_validate(i) for i in items]


@router.post("/definitions", response_model=WorkflowDefinitionResponse, status_code=status.HTTP_201_CREATED)
def create_workflow_definition(
    payload: WorkflowDefinitionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    wf = WorkflowDefinition(
        owner_id=current_user.id,
        name=payload.name.strip(),
        description=payload.description,
        nodes_json=payload.nodes_json,
        edges_json=payload.edges_json,
    )
    db.add(wf)
    db.commit()
    db.refresh(wf)
    return WorkflowDefinitionResponse.model_validate(wf)


@router.delete("/definitions/{wf_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_workflow_definition(
    wf_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    wf = db.query(WorkflowDefinition).filter(WorkflowDefinition.id == wf_id, WorkflowDefinition.owner_id == current_user.id).first()
    if not wf:
        raise HTTPException(status_code=404, detail="Workflow definition not found.")
    db.delete(wf)
    db.commit()


# ---- Live Multi-Agent Execution ----
@router.post("/run", status_code=status.HTTP_202_ACCEPTED)
@limiter.limit("10/minute")
def trigger_workflow_run(
    request: Request,
    payload: WorkflowRunRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    settings = get_settings()
    if not settings.gemini_configured:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                "Gemini API key is not configured on the backend. Set GEMINI_API_KEY in .env "
                "to run real multi-agent orchestration (mocked AI responses are disabled)."
            ),
        )

    if payload.document_id:
        doc = db.query(Document).filter(Document.id == payload.document_id, Document.owner_id == current_user.id).first()
        if not doc:
            raise HTTPException(status_code=404, detail="Attached document not found.")

    run = WorkflowRun(
        owner_id=current_user.id,
        workflow_id=payload.workflow_id,
        document_id=payload.document_id,
        user_instruction=payload.instruction.strip(),
        status="queued",
        current_agent="orchestrator",
        progress_pct=0,
        state_snapshot_json={"recipient_email": str(payload.recipient_email)},
    )
    db.add(run)
    db.commit()
    db.refresh(run)

    log_audit_event(
        db,
        action="workflow.run_started",
        resource_type="workflow_run",
        resource_id=run.id,
        actor=current_user,
        ip_address=request.client.host if request.client else None,
        details={"document_id": payload.document_id, "recipient": str(payload.recipient_email)},
    )

    background_tasks.add_task(_run_in_background, run.id)
    return {
        "run_id": run.id,
        "status": run.status,
        "message": "FlowPilot AI multi-agent workflow queued for live execution.",
    }


@router.get("/runs")
def list_runs(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    query = db.query(WorkflowRun)
    if current_user.role != "admin":
        query = query.filter(WorkflowRun.owner_id == current_user.id)
    runs = query.order_by(WorkflowRun.started_at.desc()).limit(100).all()
    return [
        {
            "id": r.id,
            "user_instruction": r.user_instruction,
            "status": r.status,
            "current_agent": r.current_agent,
            "progress_pct": r.progress_pct,
            "document_id": r.document_id,
            "error_message": r.error_message,
            "total_duration_ms": r.total_duration_ms,
            "started_at": r.started_at,
            "completed_at": r.completed_at,
        }
        for r in runs
    ]


@router.get("/runs/{run_id}")
def get_run_detail(run_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    query = db.query(WorkflowRun).filter(WorkflowRun.id == run_id)
    if current_user.role != "admin":
        query = query.filter(WorkflowRun.owner_id == current_user.id)
    run = query.first()
    if not run:
        raise HTTPException(status_code=404, detail="Workflow run not found.")

    logs = (
        db.query(ExecutionLog)
        .filter(ExecutionLog.run_id == run.id)
        .order_by(ExecutionLog.created_at.asc())
        .all()
    )
    approval = (
        db.query(ApprovalRequest)
        .filter(ApprovalRequest.run_id == run.id)
        .order_by(ApprovalRequest.created_at.desc())
        .first()
    )
    return {
        "id": run.id,
        "user_instruction": run.user_instruction,
        "status": run.status,
        "current_agent": run.current_agent,
        "progress_pct": run.progress_pct,
        "error_message": run.error_message,
        "total_duration_ms": run.total_duration_ms,
        "started_at": run.started_at,
        "completed_at": run.completed_at,
        "state_snapshot": run.state_snapshot_json,
        "logs": [
            {
                "id": l.id,
                "agent_name": l.agent_name,
                "step_number": l.step_number,
                "level": l.level,
                "message": l.message,
                "metadata": l.metadata_json,
                "created_at": l.created_at.isoformat(),
            }
            for l in logs
        ],
        "approval": {
            "id": approval.id,
            "status": approval.status,
            "summary": approval.summary,
            "payload_preview": approval.payload_preview_json,
            "reviewer_note": approval.reviewer_note,
            "decided_at": approval.decided_at.isoformat() if approval.decided_at else None,
        } if approval else None,
    }


@router.get("/runs/{run_id}/stream")
async def stream_run_status(
    run_id: str,
    current_user: User = Depends(get_current_user),
):
    """Bearer-authenticated Server-Sent Events (SSE) stream for live dashboard updates."""
    async def event_generator():
        last_log_count = -1
        for _ in range(180):  # max ~3 minutes per stream
            db = SessionLocal()
            try:
                run = db.query(WorkflowRun).filter(WorkflowRun.id == run_id).first()
                if not run or (current_user.role != "admin" and run.owner_id != current_user.id):
                    yield f"data: {json.dumps({'error': 'Run not found'})}\n\n"
                    return
                logs = (
                    db.query(ExecutionLog)
                    .filter(ExecutionLog.run_id == run.id)
                    .order_by(ExecutionLog.created_at.asc())
                    .all()
                )
                if len(logs) != last_log_count or run.status in {"awaiting_approval", "completed", "failed", "rejected"}:
                    last_log_count = len(logs)
                    payload = {
                        "run_id": run.id,
                        "status": run.status,
                        "current_agent": run.current_agent,
                        "progress_pct": run.progress_pct,
                        "error_message": run.error_message,
                        "logs": [
                            {
                                "id": l.id,
                                "agent_name": l.agent_name,
                                "step_number": l.step_number,
                                "level": l.level,
                                "message": l.message,
                                "created_at": l.created_at.isoformat(),
                            }
                            for l in logs
                        ],
                    }
                    yield f"data: {json.dumps(payload)}\n\n"
                if run.status in {"awaiting_approval", "completed", "failed", "rejected"}:
                    return
            finally:
                db.close()
            await asyncio.sleep(1.0)

    return StreamingResponse(event_generator(), media_type="text/event-stream")
