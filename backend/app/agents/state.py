import operator
from typing import Annotated, Any, Dict, List, Optional
from typing_extensions import TypedDict


class FlowPilotState(TypedDict, total=False):
    run_id: str
    owner_id: str
    user_instruction: str
    recipient_email: str
    document_id: Optional[str]
    document_path: Optional[str]
    document_type: Optional[str]
    document_text: Optional[str]
    document_filename: Optional[str]

    # Agent outputs
    orchestrator_plan: Dict[str, Any]
    research_findings: Dict[str, Any]
    data_analysis_result: Dict[str, Any]
    execution_plan: Dict[str, Any]
    communication_output: Dict[str, Any]
    monitoring_report: Dict[str, Any]
    final_execution_result: Dict[str, Any]

    # Control flow & HITL
    approval_granted: bool
    approval_decision: Optional[str]  # approved | rejected | pending
    reviewer_note: Optional[str]
    retry_count: int
    max_retries: int
    failed_agent: Optional[str]
    error_message: Optional[str]
    step_events: Annotated[List[Dict[str, Any]], operator.add]
