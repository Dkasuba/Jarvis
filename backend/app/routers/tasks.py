"""Task CRUD routes."""

import uuid
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.lead_service import TaskService
from app.enums import TaskStatus, TaskDomain
from app.schemas.business import TaskCreate, TaskUpdate, TaskRead

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.get("", response_model=list[TaskRead])
def list_tasks(
    owner_user_id: uuid.UUID = Query(...),
    status: Optional[TaskStatus] = Query(None),
    domain: Optional[TaskDomain] = Query(None),
    db: Session = Depends(get_db),
):
    return TaskService(db).list(owner_user_id, status, domain)


@router.post("", response_model=TaskRead, status_code=201)
def create_task(req: TaskCreate, db: Session = Depends(get_db)):
    return TaskService(db).create(req)


@router.patch("/{task_id}", response_model=TaskRead)
def update_task(task_id: uuid.UUID, req: TaskUpdate, db: Session = Depends(get_db)):
    try:
        return TaskService(db).update(task_id, req)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.delete("/{task_id}", status_code=204)
def delete_task(task_id: uuid.UUID, db: Session = Depends(get_db)):
    try:
        TaskService(db).delete(task_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
