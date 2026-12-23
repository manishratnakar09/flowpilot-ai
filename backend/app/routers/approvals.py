from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.core.audit import log_audit_event
from app.core.security import get_current_user
from app.database import get_db
from app.models.entities import ApprovalRequest, User, WorkflowRun
from app.orchestration.runner import resume_after_approval
from app.schemas.api_schemas import ApprovalDecisionRequest

router = APIRouter(prefix="/approvals", tags=["Human-in-the-Loop Approvals"])


@router.get("")
def list_approvals(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    q = db.query(ApprovalRequest)
    if current_user.role != "admin":
        q = q.filter(ApprovalRequest.owner_id == current_user.id)
    items = q.order_by(ApprovalRequest.created_at.desc()).all()
    return [
        {
            "id": a.id,
            "run_id": a.run_id,
            "action_type": a.action_type,
            "summary": a.summary,
            "payload_preview": a.payload_preview_json,
            "status": a.status,
            "reviewer_note": a.reviewer_note,
            "created_at": a.created_at,
            "decided_at": a.decided_at,
        }
        for a in items
    ]


@router.post("/{approval_id}/decide")
def decide_approval(
    approval_id: str,
    payload: ApprovalDecisionRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(ApprovalRequest).filter(ApprovalRequest.id == approval_id)
    if current_user.role not in {"admin", "manager"}:
        q = q.filter(ApprovalRequest.owner_id == current_user.id)
    approval = q.first()
    if not approval:
        raise HTTPException(status_code=404, detail="Approval request not found.")
    if approval.status != "pending":
        raise HTTPException(status_code=409, detail=f"Approval request already finalized as '{approval.status}'.")

    run = db.query(WorkflowRun).filter(WorkflowRun.id == approval.run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Associated workflow run not found.")

    updated_run = resume_after_approval(
        db=db,
        run=run,
        approval=approval,
        decision=payload.decision,
        reviewer_id=current_user.id,
        reviewer_note=payload.reviewer_note,
        recipient_override=str(payload.recipient_override) if payload.recipient_override else None,
        edited_subject=payload.edited_subject,
        edited_body=payload.edited_body,
    )

    log_audit_event(
        db,
        action=f"approval.{payload.decision}",
        resource_type="approval_request",
        resource_id=approval.id,
        actor=current_user,
        ip_address=request.client.host if request.client else None,
        details={"run_id": run.id, "reviewer_note": payload.reviewer_note},
    )
    return {
        "approval_id": approval.id,
        "decision": approval.status,
        "run_id": updated_run.id,
        "run_status": updated_run.status,
        "final_execution_result": (updated_run.state_snapshot_json or {}).get("final_execution_result"),
    }
