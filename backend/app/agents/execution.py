from app.agents.state import FlowPilotState
from app.tools.email_tools import dispatch_approved_email


def run_execution_node(state: FlowPilotState) -> dict:
    """Executes ONLY human-approved operations (final report persistence & optional email dispatch)."""
    approval_granted = bool(state.get("approval_granted", False))
    comm = state.get("communication_output", {})
    recipient = state.get("recipient_email") or "management@company.com"

    if not approval_granted:
        return {
            "final_execution_result": {
                "status": "blocked_pending_approval",
                "email_dispatch": {"status": "not_sent", "detail": "Human approval has not been granted."},
            },
            "step_events": [{
                "step": 8,
                "agent": "execution",
                "status": "blocked",
                "summary": "Execution held safely awaiting Human-in-the-Loop approval.",
            }],
        }

    email_result = dispatch_approved_email(
        recipient=recipient,
        subject=comm.get("email_subject", "FlowPilot AI Executive Summary"),
        body=comm.get("email_body", ""),
        approval_verified=True,
    )

    return {
        "final_execution_result": {
            "status": "completed",
            "email_dispatch": email_result,
            "report_title": comm.get("report_title", "Executive Business Report"),
        },
        "step_events": [{
            "step": 8,
            "agent": "execution",
            "status": "completed",
            "summary": f"Finalized report and processed email action ({email_result['status']}).",
        }],
    }
