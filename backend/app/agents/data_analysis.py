import json
from app.agents.state import FlowPilotState
from app.schemas.api_schemas import AnalysisInsightOutput
from app.tools.data_tools import analyze_business_dataset
from app.tools.llm_client import invoke_structured_agent

SYSTEM_PROMPT = """You are the Data Analysis Agent of FlowPilot AI.
You receive VERIFIED metrics computed deterministically by Pandas from the user's real CSV or Excel file.
Your job is to interpret these exact figures (never fabricate or alter numbers), call out top-performing products,
explain regional or trend patterns, flag anomalies, and propose concrete business recommendations.
Format currency mentions in INR where appropriate based on column names."""


def run_data_analysis_node(state: FlowPilotState) -> dict:
    doc_path = state.get("document_path")
    doc_type = (state.get("document_type") or "").lower()

    metrics_payload = None
    if doc_path and doc_type in {"csv", "xlsx"}:
        metrics_payload = analyze_business_dataset(doc_path)
    else:
        metrics_payload = {
            "note": "No CSV/Excel dataset attached; analysis based on extracted document text only.",
            "kpis": {},
            "top_products": [],
            "regional_breakdown": [],
            "trend_series": [],
            "anomalies": ["Quantitative CSV/Excel metrics unavailable because no spreadsheet was attached."],
            "charts": {},
        }

    user_prompt = f"""User instruction: {state['user_instruction']}
Research highlights: {json.dumps(state.get('research_findings', {}).get('key_questions', []))}

Verified Pandas Analysis JSON:
{json.dumps(metrics_payload, indent=2)[:7000]}

Provide executive-grade analytical insights grounded strictly in these exact numbers."""

    insights = invoke_structured_agent(SYSTEM_PROMPT, user_prompt, AnalysisInsightOutput)
    combined = {
        **metrics_payload,
        "insights": insights.model_dump(),
    }
    return {
        "data_analysis_result": combined,
        "step_events": [{
            "step": 3,
            "agent": "data_analysis",
            "status": "completed",
            "summary": insights.headline,
        }],
    }
