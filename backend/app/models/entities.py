import uuid
from datetime import datetime, timezone
from sqlalchemy import (
    Boolean, Column, DateTime, Float, ForeignKey, Integer, JSON, String, Text, Index
)
from sqlalchemy.orm import relationship
from app.database import Base


def _uuid() -> str:
    return str(uuid.uuid4())


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=_uuid)
    full_name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(32), nullable=False, default="analyst")  # admin | manager | analyst
    organization = Column(String(160), nullable=True)
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)

    documents = relationship("Document", back_populates="owner", cascade="all, delete-orphan")
    workflows = relationship("WorkflowDefinition", back_populates="owner", cascade="all, delete-orphan")
    runs = relationship("WorkflowRun", back_populates="owner", cascade="all, delete-orphan")


class Document(Base):
    __tablename__ = "documents"

    id = Column(String(36), primary_key=True, default=_uuid)
    owner_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    filename = Column(String(255), nullable=False)
    stored_path = Column(String(500), nullable=False)
    file_type = Column(String(32), nullable=False)  # csv | xlsx | pdf | docx | txt
    size_bytes = Column(Integer, nullable=False)
    row_count = Column(Integer, nullable=True)
    columns_json = Column(JSON, nullable=True)
    extracted_preview = Column(Text, nullable=True)
    sha256_hash = Column(String(64), nullable=False)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)

    owner = relationship("User", back_populates="documents")


class WorkflowDefinition(Base):
    __tablename__ = "workflow_definitions"

    id = Column(String(36), primary_key=True, default=_uuid)
    owner_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(160), nullable=False)
    description = Column(Text, nullable=True)
    nodes_json = Column(JSON, nullable=False)   # Drag-and-drop workflow builder nodes
    edges_json = Column(JSON, nullable=False)   # Connections between agents
    is_template = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)

    owner = relationship("User", back_populates="workflows")


class WorkflowRun(Base):
    __tablename__ = "workflow_runs"

    id = Column(String(36), primary_key=True, default=_uuid)
    owner_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    workflow_id = Column(String(36), ForeignKey("workflow_definitions.id", ondelete="SET NULL"), nullable=True)
    document_id = Column(String(36), ForeignKey("documents.id", ondelete="SET NULL"), nullable=True)
    user_instruction = Column(Text, nullable=False)
    status = Column(String(32), nullable=False, default="queued", index=True)
    # queued | running | awaiting_approval | completed | failed | rejected
    current_agent = Column(String(64), nullable=True)
    progress_pct = Column(Integer, nullable=False, default=0)
    state_snapshot_json = Column(JSON, nullable=True)  # Full LangGraph checkpoint state
    error_message = Column(Text, nullable=True)
    total_duration_ms = Column(Integer, nullable=True)
    started_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    owner = relationship("User", back_populates="runs")
    tasks = relationship("AgentTask", back_populates="run", cascade="all, delete-orphan")
    logs = relationship("ExecutionLog", back_populates="run", cascade="all, delete-orphan")
    approvals = relationship("ApprovalRequest", back_populates="run", cascade="all, delete-orphan")
    reports = relationship("BusinessReport", back_populates="run", cascade="all, delete-orphan")
    email_drafts = relationship("EmailDraft", back_populates="run", cascade="all, delete-orphan")


class AgentTask(Base):
    __tablename__ = "agent_tasks"

    id = Column(String(36), primary_key=True, default=_uuid)
    run_id = Column(String(36), ForeignKey("workflow_runs.id", ondelete="CASCADE"), nullable=True, index=True)
    owner_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    agent_name = Column(String(64), nullable=False, index=True)
    priority = Column(String(16), nullable=False, default="medium")  # high | medium | low
    status = Column(String(32), nullable=False, default="pending")   # pending | in_progress | completed | failed | retrying
    dependencies_json = Column(JSON, nullable=True)
    output_json = Column(JSON, nullable=True)
    retry_count = Column(Integer, nullable=False, default=0)
    duration_ms = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)

    run = relationship("WorkflowRun", back_populates="tasks")


class ExecutionLog(Base):
    __tablename__ = "execution_logs"

    id = Column(String(36), primary_key=True, default=_uuid)
    run_id = Column(String(36), ForeignKey("workflow_runs.id", ondelete="CASCADE"), nullable=False, index=True)
    agent_name = Column(String(64), nullable=False)
    step_number = Column(Integer, nullable=False, default=0)
    level = Column(String(16), nullable=False, default="INFO")  # INFO | WARN | ERROR | SUCCESS
    message = Column(Text, nullable=False)
    metadata_json = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)

    run = relationship("WorkflowRun", back_populates="logs")


class ApprovalRequest(Base):
    __tablename__ = "approval_requests"

    id = Column(String(36), primary_key=True, default=_uuid)
    run_id = Column(String(36), ForeignKey("workflow_runs.id", ondelete="CASCADE"), nullable=False, index=True)
    owner_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    action_type = Column(String(64), nullable=False)  # final_report_and_email | external_webhook
    summary = Column(Text, nullable=False)
    payload_preview_json = Column(JSON, nullable=False)
    status = Column(String(24), nullable=False, default="pending", index=True)  # pending | approved | rejected
    reviewer_id = Column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    reviewer_note = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    decided_at = Column(DateTime(timezone=True), nullable=True)

    run = relationship("WorkflowRun", back_populates="approvals")


class BusinessReport(Base):
    __tablename__ = "business_reports"

    id = Column(String(36), primary_key=True, default=_uuid)
    run_id = Column(String(36), ForeignKey("workflow_runs.id", ondelete="CASCADE"), nullable=False, index=True)
    owner_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(220), nullable=False)
    executive_summary = Column(Text, nullable=False)
    markdown_content = Column(Text, nullable=False)
    metrics_json = Column(JSON, nullable=True)
    charts_json = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)

    run = relationship("WorkflowRun", back_populates="reports")


class EmailDraft(Base):
    __tablename__ = "email_drafts"

    id = Column(String(36), primary_key=True, default=_uuid)
    run_id = Column(String(36), ForeignKey("workflow_runs.id", ondelete="CASCADE"), nullable=False, index=True)
    owner_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    recipient = Column(String(255), nullable=False)
    cc = Column(String(500), nullable=True)
    subject = Column(String(255), nullable=False)
    body = Column(Text, nullable=False)
    dispatch_status = Column(String(32), nullable=False, default="draft")  # draft | approved_queued | sent | smtp_disabled_logged | rejected
    sent_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)

    run = relationship("WorkflowRun", back_populates="email_drafts")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(String(36), primary_key=True, default=_uuid)
    actor_id = Column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    actor_email = Column(String(255), nullable=True)
    action = Column(String(120), nullable=False, index=True)
    resource_type = Column(String(64), nullable=False)
    resource_id = Column(String(64), nullable=True)
    ip_address = Column(String(64), nullable=True)
    details_json = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)

    __table_args__ = (Index("ix_audit_action_created", "action", "created_at"),)
