from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.database import get_db
from app.models.entities import (
    AgentTask, ApprovalRequest, BusinessReport, Document, EmailDraft, User, WorkflowRun
)

router = APIRouter(prefix="/analytics", tags=["Analytics & Reports"])


@router.get("/overview")
def get_dashboard_overview(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    is_admin = current_user.role == "admin"

    run_q = db.query(WorkflowRun)
    task_q = db.query(AgentTask)
    doc_q = db.query(Document)
    app_q = db.query(ApprovalRequest)
    rep_q = db.query(BusinessReport)
    if not is_admin:
        run_q = run_q.filter(WorkflowRun.owner_id == current_user.id)
        task_q = task_q.filter(AgentTask.owner_id == current_user.id)
        doc_q = doc_q.filter(Document.owner_id == current_user.id)
        app_q = app_q.filter(ApprovalRequest.owner_id == current_user.id)
        rep_q = rep_q.filter(BusinessReport.owner_id == current_user.id)

    total_runs = run_q.count()
    completed_runs = run_q.filter(WorkflowRun.status == "completed").count()
    pending_approvals = app_q.filter(ApprovalRequest.status == "pending").count()
    failed_runs = run_q.filter(WorkflowRun.status == "failed").count()
    total_docs = doc_q.count()
    total_reports = rep_q.count()

    avg_duration_ms = run_q.filter(WorkflowRun.total_duration_ms.isnot(None)).with_entities(
        func.avg(WorkflowRun.total_duration_ms)
    ).scalar()

    # Agent activity distribution
    agent_stats_rows = (
        task_q.with_entities(AgentTask.agent_name, func.count(AgentTask.id), func.avg(AgentTask.duration_ms))
        .group_by(AgentTask.agent_name)
        .all()
    )
    agent_metrics = [
        {
            "agent": row[0].replace("_", " ").title(),
            "tasks": int(row[1]),
            "avg_ms": int(row[2] or 0),
        }
        for row in agent_stats_rows
    ]

    status_rows = (
        run_q.with_entities(WorkflowRun.status, func.count(WorkflowRun.id))
        .group_by(WorkflowRun.status)
        .all()
    )
    run_status_breakdown = [{"status": r[0], "count": int(r[1])} for r in status_rows]

    success_rate = round((completed_runs / total_runs) * 100, 1) if total_runs > 0 else 0.0

    return {
        "kpis": {
            "total_runs": total_runs,
            "completed_runs": completed_runs,
            "failed_runs": failed_runs,
            "pending_approvals": pending_approvals,
            "total_documents": total_docs,
            "total_reports": total_reports,
            "success_rate_pct": success_rate,
            "avg_run_duration_ms": int(avg_duration_ms or 0),
        },
        "agent_metrics": agent_metrics,
        "run_status_breakdown": run_status_breakdown,
    }


@router.get("/reports")
def list_reports(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    q = db.query(BusinessReport)
    if current_user.role != "admin":
        q = q.filter(BusinessReport.owner_id == current_user.id)
    reports = q.order_by(BusinessReport.created_at.desc()).all()
    return [
        {
            "id": r.id,
            "run_id": r.run_id,
            "title": r.title,
            "executive_summary": r.executive_summary,
            "markdown_content": r.markdown_content,
            "metrics": r.metrics_json,
            "charts": r.charts_json,
            "created_at": r.created_at,
        }
        for r in reports
    ]


@router.get("/email-drafts")
def list_email_drafts(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    q = db.query(EmailDraft)
    if current_user.role != "admin":
        q = q.filter(EmailDraft.owner_id == current_user.id)
    drafts = q.order_by(EmailDraft.created_at.desc()).all()
    return [
        {
            "id": d.id,
            "run_id": d.run_id,
            "recipient": d.recipient,
            "subject": d.subject,
            "body": d.body,
            "dispatch_status": d.dispatch_status,
            "sent_at": d.sent_at,
            "created_at": d.created_at,
        }
        for d in drafts
    ]
