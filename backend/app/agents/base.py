import time
from typing import Any, Callable, Dict, Optional
from sqlalchemy.orm import Session
from app.models.entities import AgentTask, ExecutionLog, WorkflowRun


def emit_log(
    db: Session,
    run_id: str,
    agent_name: str,
    step_number: int,
    message: str,
    level: str = "INFO",
    metadata: Optional[Dict[str, Any]] = None,
) -> None:
    log = ExecutionLog(
        run_id=run_id,
        agent_name=agent_name,
        step_number=step_number,
        level=level,
        message=message,
        metadata_json=metadata,
    )
    db.add(log)
    db.commit()


def update_run_progress(db: Session, run_id: str, agent_name: str, progress_pct: int, status: str = "running") -> None:
    run = db.query(WorkflowRun).filter(WorkflowRun.id == run_id).first()
    if run:
        run.current_agent = agent_name
        run.progress_pct = progress_pct
        run.status = status
        db.commit()


def record_agent_task(
    db: Session,
    run_id: str,
    owner_id: str,
    agent_name: str,
    title: str,
    description: str,
    status: str,
    duration_ms: int,
    output_json: Optional[Dict[str, Any]] = None,
    priority: str = "high",
    retry_count: int = 0,
    dependencies: Optional[list] = None,
) -> AgentTask:
    task = AgentTask(
        run_id=run_id,
        owner_id=owner_id,
        agent_name=agent_name,
        title=title,
        description=description,
        priority=priority,
        status=status,
        duration_ms=duration_ms,
        output_json=output_json,
        retry_count=retry_count,
        dependencies_json=dependencies or [],
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def timed_call(fn: Callable[[], Any]):
    t0 = time.perf_counter()
    res = fn()
    elapsed_ms = int((time.perf_counter() - t0) * 1000)
    return res, elapsed_ms
