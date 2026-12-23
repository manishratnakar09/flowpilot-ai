import json
from app.agents.state import FlowPilotState
from app.schemas.api_schemas import CommunicationOutput
from app.tools.llm_client import invoke_structured_agent

SYSTEM_PROMPT = """You are the Communication Agent of FlowPilot AI.
Draft a polished executive business summary, a well-structured Markdown report (with tables for top products/KPIs),
and a crisp, board-ready email to management grounded STRICTLY in the verified analysis figures provided.
Do NOT invent statistics or fake names. Include clear action items and next steps from the Planning Agent.
Remember: this email will be reviewed by a human before dispatch."""


def run_communication_node(state: FlowPilotState) -> dict:
    analysis = state.get("data_analysis_result", {})
    plan = state.get("execution_plan", {})
    payload = {
        "kpis": analysis.get("kpis", {}),
        "top_products": analysis.get("top_products", [])[:6],
        "regional_breakdown": analysis.get("regional_breakdown", [])[:6],
        "insights": analysis.get("insights", {}),
        "anomalies": analysis.get("anomalies", []),
        "strategy_summary": plan.get("strategy_summary", ""),
        "execution_steps": plan.get("execution_steps", [])[:6],
    }
    user_prompt = f"""User instruction: {state['user_instruction']}
Target email recipient: {state.get('recipient_email', 'management@company.com')}

Verified Analysis & Plan Context:
{json.dumps(payload, indent=2)[:8000]}

Produce the report title, executive summary, full Markdown business report, management email subject, email body, and short notification snippet."""

    result = invoke_structured_agent(SYSTEM_PROMPT, user_prompt, CommunicationOutput, temperature=0.3)
    return {
        "communication_output": result.model_dump(),
        "step_events": [{
            "step": 5,
            "agent": "communication",
            "status": "completed",
            "summary": f"Prepared report '{result.report_title}' and management email draft.",
        }],
    }
