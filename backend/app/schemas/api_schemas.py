from datetime import datetime
from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field


# ---------- Auth ----------
class RegisterRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    organization: Optional[str] = Field(default=None, max_length=160)
    role: Literal["analyst", "manager", "admin"] = "analyst"


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=128)


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    full_name: str
    email: str
    role: str
    organization: Optional[str]
    is_active: bool
    created_at: datetime


class AuthTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in_minutes: int
    user: UserResponse


# ---------- Documents ----------
class DocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    filename: str
    file_type: str
    size_bytes: int
    row_count: Optional[int]
    columns_json: Optional[List[str]]
    extracted_preview: Optional[str]
    sha256_hash: str
    created_at: datetime


# ---------- Workflows ----------
class WorkflowDefinitionCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=160)
    description: Optional[str] = None
    nodes_json: List[Dict[str, Any]]
    edges_json: List[Dict[str, Any]]


class WorkflowDefinitionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    name: str
    description: Optional[str]
    nodes_json: List[Dict[str, Any]]
    edges_json: List[Dict[str, Any]]
    is_template: bool
    created_at: datetime
    updated_at: datetime


class WorkflowRunRequest(BaseModel):
    instruction: str = Field(..., min_length=5, max_length=4000)
    document_id: Optional[str] = None
    workflow_id: Optional[str] = None
    recipient_email: Optional[EmailStr] = "management@company.com"


class ApprovalDecisionRequest(BaseModel):
    decision: Literal["approved", "rejected"]
    reviewer_note: Optional[str] = Field(default=None, max_length=1000)
    recipient_override: Optional[EmailStr] = None
    edited_subject: Optional[str] = Field(default=None, max_length=255)
    edited_body: Optional[str] = Field(default=None, max_length=15000)


class AgentTaskCreate(BaseModel):
    title: str = Field(..., min_length=2, max_length=200)
    description: Optional[str] = None
    agent_name: str = Field(..., min_length=2, max_length=64)
    priority: Literal["high", "medium", "low"] = "medium"


class AgentTaskUpdate(BaseModel):
    status: Optional[Literal["pending", "in_progress", "completed", "failed", "retrying"]] = None
    priority: Optional[Literal["high", "medium", "low"]] = None
    description: Optional[str] = None


class AgentTaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    run_id: Optional[str]
    title: str
    description: Optional[str]
    agent_name: str
    priority: str
    status: str
    dependencies_json: Optional[List[str]]
    retry_count: int
    duration_ms: Optional[int]
    created_at: datetime


# ---------- Structured LLM Outputs for Agents ----------
class SubtaskPlan(BaseModel):
    agent: Literal["research", "data_analysis", "planning", "communication", "monitoring", "execution"]
    title: str
    objective: str
    priority: Literal["high", "medium", "low"] = "medium"
    depends_on: List[str] = Field(default_factory=list)


class OrchestratorOutput(BaseModel):
    intent_summary: str
    requires_data_analysis: bool
    requires_document_research: bool
    requires_email_draft: bool
    risk_level: Literal["low", "medium", "high"]
    subtasks: List[SubtaskPlan]


class ResearchOutput(BaseModel):
    data_requirements: List[str]
    key_questions: List[str]
    document_highlights: List[str]
    research_summary: str


class AnalysisInsightOutput(BaseModel):
    headline: str
    key_findings: List[str]
    top_performer_commentary: str
    anomalies_or_risks: List[str]
    strategic_recommendations: List[str]


class ExecutionPlanItem(BaseModel):
    step_order: int
    task_title: str
    owner_agent: str
    priority: Literal["high", "medium", "low"]
    dependencies: List[str] = Field(default_factory=list)
    estimated_effort: str
    success_metric: str


class PlanningOutput(BaseModel):
    strategy_summary: str
    execution_steps: List[ExecutionPlanItem]
    risk_mitigations: List[str]


class CommunicationOutput(BaseModel):
    report_title: str
    executive_summary: str
    markdown_report: str
    email_subject: str
    email_body: str
    notification_snippet: str


class MonitoringOutput(BaseModel):
    overall_health: Literal["healthy", "degraded", "failed"]
    checks_passed: List[str]
    issues_detected: List[str]
    should_retry: bool
    retry_target_agent: Optional[str] = None
    audit_summary: str
