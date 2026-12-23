import json
from app.agents.state import FlowPilotState
from app.schemas.api_schemas import PlanningOutput
from app.tools.llm_client import invoke_structured_agent

SYSTEM_PROMPT = """You are the Planning Agent of FlowPilot AI.
Using the orchestrator decomposition, research requirements, and verified data insights,
create an actionable, prioritized execution plan with clear task dependencies, realistic effort estimates,
measurable success metrics, and risk mitigations. Keep recommendations concrete and business-ready."""


def run_planning_node(state: FlowPilotState) -> dict:
    analysis = state.get("data_analysis_result", {})
    compact_context = {
        "kpis": analysis.get("kpis", {}),
        "top_products": analysis.get("top_products", [])[:5],
        "anomalies": analysis.get("anomalies", []),
        "recommendations": analysis.get("insights", {}).get("strategic_recommendations", []),
    }
    user_prompt = f"""User instruction: {state['user_instruction']}
Orchestrator subtasks: {json.dumps(state.get('orchestrator_plan', {}).get('subtasks', []))}
Data analysis summary: {json.dumps(compact_context, indent=2)}

Generate the prioritized execution plan and risk mitigations."""

    result = invoke_structured_agent(SYSTEM_PROMPT, user_prompt, PlanningOutput)
    return {
        "execution_plan": result.model_dump(),
        "step_events": [{
            "step": 4,
            "agent": "planning",
            "status": "completed",
            "summary": result.strategy_summary[:240],
        }],
    }
