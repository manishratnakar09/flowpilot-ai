import json
from app.agents.state import FlowPilotState
from app.schemas.api_schemas import MonitoringOutput
from app.tools.llm_client import invoke_structured_agent

SYSTEM_PROMPT = """You are the Monitoring Agent of FlowPilot AI.
Audit the outputs produced by Orchestrator, Research, Data Analysis, Planning, and Communication agents.
Verify completeness, check for missing summaries/emails/KPIs, evaluate reliability, and decide whether a recoverable
agent step should be retried before forwarding to Human-in-the-Loop approval.
Only set should_retry=true if a critical deliverable (executive summary, email body, or core insights) is genuinely missing or broken."""


def run_monitoring_node(state: FlowPilotState) -> dict:
    checks = {
        "has_orchestrator_plan": bool(state.get("orchestrator_plan")),
        "has_research_findings": bool(state.get("research_findings")),
        "has_data_analysis": bool(state.get("data_analysis_result", {}).get("insights")),
        "has_execution_plan": bool(state.get("execution_plan", {}).get("execution_steps")),
        "has_report_markdown": bool(state.get("communication_output", {}).get("markdown_report")),
        "has_email_draft": bool(state.get("communication_output", {}).get("email_body")),
        "kpis_present": bool(state.get("data_analysis_result", {}).get("kpis")),
        "retry_count": state.get("retry_count", 0),
        "max_retries": state.get("max_retries", 2),
    }

    user_prompt = f"""User instruction: {state['user_instruction']}
Stage health checks:
{json.dumps(checks, indent=2)}

Report headline: {state.get('communication_output', {}).get('report_title', 'MISSING')}
Email subject: {state.get('communication_output', {}).get('email_subject', 'MISSING')}
Detected data anomalies: {json.dumps(state.get('data_analysis_result', {}).get('anomalies', []))}

Perform quality and safety monitoring audit before Human-in-the-Loop approval."""

    result = invoke_structured_agent(SYSTEM_PROMPT, user_prompt, MonitoringOutput, temperature=0.1)
    # Prevent infinite retries
    retry_count = state.get("retry_count", 0)
    max_retries = state.get("max_retries", 2)
    should_retry = result.should_retry and retry_count < max_retries and bool(result.retry_target_agent)
    updates = result.model_dump()
    updates["should_retry"] = should_retry

    return {
        "monitoring_report": updates,
        "retry_count": retry_count + (1 if should_retry else 0),
        "step_events": [{
            "step": 6,
            "agent": "monitoring",
            "status": "completed" if not should_retry else "retrying",
            "summary": result.audit_summary[:240],
        }],
    }
