from app.agents.state import FlowPilotState
from app.schemas.api_schemas import ResearchOutput
from app.tools.llm_client import invoke_structured_agent

SYSTEM_PROMPT = """You are the Research Agent of FlowPilot AI.
Your job is to determine what data and evidence are needed to answer the user's instruction,
inspect the attached document preview/context carefully, highlight critical facts, and write a concise research summary.
Do NOT invent numbers that are absent from the provided document text; explicitly note any missing fields."""


def run_research_node(state: FlowPilotState) -> dict:
    doc_text = state.get("document_text") or "No document text provided."
    plan = state.get("orchestrator_plan", {})
    user_prompt = f"""User instruction: {state['user_instruction']}
Orchestrator intent: {plan.get('intent_summary', '')}
Attached filename: {state.get('document_filename') or 'None'}

Document extract:
{doc_text[:6000]}

Identify data requirements, key analytical questions, document highlights, and summarize findings."""

    result = invoke_structured_agent(SYSTEM_PROMPT, user_prompt, ResearchOutput)
    return {
        "research_findings": result.model_dump(),
        "step_events": [{
            "step": 2,
            "agent": "research",
            "status": "completed",
            "summary": result.research_summary[:240],
        }],
    }
