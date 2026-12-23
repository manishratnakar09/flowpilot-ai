from app.agents.state import FlowPilotState
from app.schemas.api_schemas import OrchestratorOutput
from app.tools.llm_client import invoke_structured_agent

SYSTEM_PROMPT = """You are the Orchestrator Agent of FlowPilot AI, an enterprise multi-agent automation platform.
Analyze the user's natural-language business instruction and decompose it into concrete subtasks for specialized agents:
- research: identify required data, inspect attached documents, extract context
- data_analysis: analyze uploaded CSV/Excel datasets for KPIs, top performers, anomalies, trends
- planning: build prioritized execution plan with dependencies and success metrics
- communication: draft executive business summary and professional email
- monitoring: validate outputs, check data completeness, detect errors or missing pieces
- execution: execute approved operations (generate final report, dispatch approved email)

Mark risk_level accurately: any request involving external emails, executive communication, or financial decisions should be 'medium' or 'high' so Human-in-the-Loop approval is enforced.
Return strictly structured JSON matching the schema."""


def run_orchestrator_node(state: FlowPilotState) -> dict:
    doc_note = (
        f"Attached file: {state.get('document_filename')} (type: {state.get('document_type')})"
        if state.get("document_filename")
        else "No file attached yet."
    )
    user_prompt = f"""User instruction: {state['user_instruction']}
Recipient email context: {state.get('recipient_email', 'management@company.com')}
{doc_note}

Create a clear task decomposition and determine which specialized agents are required."""

    result = invoke_structured_agent(SYSTEM_PROMPT, user_prompt, OrchestratorOutput)
    return {
        "orchestrator_plan": result.model_dump(),
        "step_events": [{
            "step": 1,
            "agent": "orchestrator",
            "status": "completed",
            "summary": result.intent_summary,
            "subtask_count": len(result.subtasks),
        }],
    }
