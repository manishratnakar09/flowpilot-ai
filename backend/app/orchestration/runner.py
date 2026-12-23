import time
from datetime import datetime, timezone
from typing import Any, Dict
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models.entities import (
    ApprovalRequest, BusinessReport, Document, EmailDraft, WorkflowRun
)
from app.agents.base import emit_log, record_agent_task, update_run_progress
from app.agents.state import FlowPilotState
from app.orchestration.graph import pre_approval_graph, execution_graph
from app.tools.llm_client import LLMConfigurationError

AGENT_PROGRESS = {
    "orchestrator": (1, 15, "Orchestrator decomposed instruction into multi-agent subtasks"),
    "research": (2, 30, "Research Agent identified data requirements and context highlights"),
    "data_analysis": (3, 50, "Data Analysis Agent ran Pandas metrics and generated Gemini insights"),
    "planning": (4, 65, "Planning Agent generated prioritized execution strategy"),
    "communication": (5, 80, "Communication Agent drafted executive report and management email"),
    "monitoring": (6, 90, "Monitoring Agent audited stage integrity and risk controls"),
}


def execute_workflow_run(db: Session, run_id: str) -> WorkflowRun:
    """Runs the compiled LangGraph multi-agent workflow, streaming node completions into PostgreSQL."""
    settings = get_settings()
    run = db.query(WorkflowRun).filter(WorkflowRun.id == run_id).first()
    if not run:
        raise ValueError(f"WorkflowRun {run_id} not found.")

    doc = None
    if run.document_id:
        doc = db.query(Document).filter(Document.id == run.document_id).first()

    # Determine recipient from initial snapshot if supplied
    snapshot = run.state_snapshot_json or {}
    recipient = snapshot.get("recipient_email", "management@company.com")

    initial_state: FlowPilotState = {
        "run_id": run.id,
        "owner_id": run.owner_id,
        "user_instruction": run.user_instruction,
        "recipient_email": recipient,
        "document_id": doc.id if doc else None,
        "document_path": doc.stored_path if doc else None,
        "document_type": doc.file_type if doc else None,
        "document_filename": doc.filename if doc else None,
        "document_text": doc.extracted_preview if doc else None,
        "retry_count": 0,
        "max_retries": settings.AGENT_MAX_RETRIES,
        "approval_granted": False,
        "approval_decision": "pending",
        "step_events": [],
    }

    update_run_progress(db, run.id, "orchestrator", 5, "running")
    emit_log(db, run.id, "orchestrator", 0, "Initialized FlowPilot AI LangGraph workflow execution.")

    t_start = time.perf_counter()
    merged_state: Dict[str, Any] = dict(initial_state)

    try:
        for update in pre_approval_graph.stream(initial_state, stream_mode="updates"):
            for node_name, node_delta in update.items():
                node_elapsed_ms = int((time.perf_counter() - t_start) * 1000)
                for k, v in node_delta.items():
                    if k == "step_events":
                        merged_state.setdefault("step_events", []).extend(v)
                    else:
                        merged_state[k] = v

                step_num, pct, desc = AGENT_PROGRESS.get(node_name, (0, 50, f"{node_name} completed"))
                update_run_progress(db, run.id, node_name, pct, "running")
                emit_log(
                    db,
                    run.id,
                    node_name,
                    step_num,
                    desc,
                    level="SUCCESS",
                    metadata={"progress_pct": pct},
                )
                record_agent_task(
                    db=db,
                    run_id=run.id,
                    owner_id=run.owner_id,
                    agent_name=node_name,
                    title=f"{node_name.replace('_', ' ').title()} Stage",
                    description=desc,
                    status="completed",
                    duration_ms=node_elapsed_ms,
                    output_json={"step": step_num},
                    retry_count=merged_state.get("retry_count", 0),
                )

        # Persist HITL Approval Request (Step 7) — NEVER send emails automatically
        comm = merged_state.get("communication_output", {})
        analysis = merged_state.get("data_analysis_result", {})

        draft = EmailDraft(
            run_id=run.id,
            owner_id=run.owner_id,
            recipient=recipient,
            subject=comm.get("email_subject", "Executive Business Summary"),
            body=comm.get("email_body", ""),
            dispatch_status="draft",
        )
        db.add(draft)
        db.commit()
        db.refresh(draft)

        approval = ApprovalRequest(
            run_id=run.id,
            owner_id=run.owner_id,
            action_type="final_report_and_email",
            summary=f"Review executive report '{comm.get('report_title', 'Business Report')}' and management email draft to {recipient}.",
            payload_preview_json={
                "email_draft_id": draft.id,
                "recipient": recipient,
                "email_subject": draft.subject,
                "email_body": draft.body,
                "report_title": comm.get("report_title"),
                "executive_summary": comm.get("executive_summary"),
                "kpis": analysis.get("kpis", {}),
                "top_products": analysis.get("top_products", [])[:5],
            },
            status="pending",
        )
        db.add(approval)

        run.state_snapshot_json = merged_state
        run.status = "awaiting_approval"
        run.current_agent = "human_approval"
        run.progress_pct = 92
        run.total_duration_ms = int((time.perf_counter() - t_start) * 1000)
        db.commit()

        emit_log(
            db,
            run.id,
            "human_approval",
            7,
            "Pipeline paused safely for Human-in-the-Loop review and approval.",
            level="WARN",
            metadata={"approval_id": approval.id},
        )
        db.refresh(run)
        return run

    except LLMConfigurationError as exc:
        run.status = "failed"
        run.error_message = str(exc)
        run.current_agent = "config_error"
        run.completed_at = datetime.now(timezone.utc)
        db.commit()
        emit_log(db, run.id, "monitoring", 0, str(exc), level="ERROR")
        raise
    except Exception as exc:
        run.status = "failed"
        run.error_message = str(exc)
        run.completed_at = datetime.now(timezone.utc)
        run.total_duration_ms = int((time.perf_counter() - t_start) * 1000)
        db.commit()
        emit_log(db, run.id, run.current_agent or "monitoring", 0, f"Execution failed: {exc}", level="ERROR")
        raise


def resume_after_approval(
    db: Session,
    run: WorkflowRun,
    approval: ApprovalRequest,
    decision: str,
    reviewer_id: str,
    reviewer_note: str | None = None,
    recipient_override: str | None = None,
    edited_subject: str | None = None,
    edited_body: str | None = None,
) -> WorkflowRun:
    """Resumes Step 8 (Execution Agent) after explicit human approval or records safe rejection."""
    now = datetime.now(timezone.utc)
    approval.status = decision
    approval.reviewer_id = reviewer_id
    approval.reviewer_note = reviewer_note
    approval.decided_at = now

    draft = db.query(EmailDraft).filter(EmailDraft.run_id == run.id).order_by(EmailDraft.created_at.desc()).first()
    snapshot = dict(run.state_snapshot_json or {})
    comm = dict(snapshot.get("communication_output") or {})

    if recipient_override:
        snapshot["recipient_email"] = recipient_override
        if draft:
            draft.recipient = recipient_override
    if edited_subject:
        comm["email_subject"] = edited_subject
        if draft:
            draft.subject = edited_subject
    if edited_body:
        comm["email_body"] = edited_body
        if draft:
            draft.body = edited_body
    snapshot["communication_output"] = comm

    if decision == "rejected":
        if draft:
            draft.dispatch_status = "rejected"
        run.status = "rejected"
        run.current_agent = "human_approval"
        run.progress_pct = 100
        run.completed_at = now
        run.state_snapshot_json = snapshot
        db.commit()
        emit_log(db, run.id, "human_approval", 7, f"Output rejected by reviewer. Note: {reviewer_note or 'N/A'}", level="WARN")
        db.refresh(run)
        return run

    # Approved -> execute Step 8 via LangGraph Execution Agent
    snapshot["approval_granted"] = True
    snapshot["approval_decision"] = "approved"
    snapshot["reviewer_note"] = reviewer_note

    t0 = time.perf_counter()
    final_state = execution_graph.invoke(snapshot)
    exec_result = final_state.get("final_execution_result", {})
    email_status = exec_result.get("email_dispatch", {}).get("status", "smtp_disabled_logged")

    if draft:
        draft.dispatch_status = email_status
        if email_status == "sent":
            draft.sent_at = now

    analysis = snapshot.get("data_analysis_result", {})
    report = BusinessReport(
        run_id=run.id,
        owner_id=run.owner_id,
        title=comm.get("report_title", "Executive Business Report"),
        executive_summary=comm.get("executive_summary", ""),
        markdown_content=comm.get("markdown_report", ""),
        metrics_json=analysis.get("kpis", {}),
        charts_json=analysis.get("charts", {}),
    )
    db.add(report)

    elapsed_ms = int((time.perf_counter() - t0) * 1000)
    record_agent_task(
        db=db,
        run_id=run.id,
        owner_id=run.owner_id,
        agent_name="execution",
        title="Execute Approved Report & Email Action",
        description=exec_result.get("email_dispatch", {}).get("detail", "Finalized report."),
        status="completed",
        duration_ms=elapsed_ms,
        output_json=exec_result,
    )

    snapshot["final_execution_result"] = exec_result
    run.state_snapshot_json = snapshot
    run.status = "completed"
    run.current_agent = "execution"
    run.progress_pct = 100
    run.completed_at = now
    db.commit()

    emit_log(
        db,
        run.id,
        "execution",
        8,
        f"Approved output executed. Final report saved; email status: {email_status}.",
        level="SUCCESS",
        metadata=exec_result,
    )
    db.refresh(run)
    return run
