from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.database import get_db
from app.models.entities import AgentTask, User
from app.schemas.api_schemas import AgentTaskCreate, AgentTaskResponse, AgentTaskUpdate

router = APIRouter(prefix="/tasks", tags=["Task Management"])


@router.get("", response_model=List[AgentTaskResponse])
def list_tasks(
    status_filter: Optional[str] = Query(default=None, alias="status"),
    agent_name: Optional[str] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(AgentTask)
    if current_user.role != "admin":
        q = q.filter(AgentTask.owner_id == current_user.id)
    if status_filter:
        q = q.filter(AgentTask.status == status_filter)
    if agent_name:
        q = q.filter(AgentTask.agent_name == agent_name)
    return [AgentTaskResponse.model_validate(t) for t in q.order_by(AgentTask.created_at.desc()).limit(200).all()]


@router.post("", response_model=AgentTaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(
    payload: AgentTaskCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    task = AgentTask(
        owner_id=current_user.id,
        title=payload.title.strip(),
        description=payload.description,
        agent_name=payload.agent_name.strip().lower(),
        priority=payload.priority,
        status="pending",
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return AgentTaskResponse.model_validate(task)


@router.patch("/{task_id}", response_model=AgentTaskResponse)
def update_task(
    task_id: str,
    payload: AgentTaskUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(AgentTask).filter(AgentTask.id == task_id)
    if current_user.role != "admin":
        q = q.filter(AgentTask.owner_id == current_user.id)
    task = q.first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found.")
    if payload.status is not None:
        task.status = payload.status
    if payload.priority is not None:
        task.priority = payload.priority
    if payload.description is not None:
        task.description = payload.description
    db.commit()
    db.refresh(task)
    return AgentTaskResponse.model_validate(task)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(AgentTask).filter(AgentTask.id == task_id)
    if current_user.role != "admin":
        q = q.filter(AgentTask.owner_id == current_user.id)
    task = q.first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found.")
    db.delete(task)
    db.commit()
