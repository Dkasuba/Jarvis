"""Lead CRUD routes."""

import uuid
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.lead_service import LeadService
from app.enums import LeadStage
from app.schemas.business import LeadCreate, LeadUpdate, LeadRead, TaskRead, CreateTaskFromLeadRequest

router = APIRouter(prefix="/leads", tags=["leads"])


@router.post("", response_model=LeadRead, status_code=201)
def create_lead(req: LeadCreate, db: Session = Depends(get_db)):
    return LeadService(db).create(req)


@router.get("", response_model=list[LeadRead])
def list_leads(
    owner_user_id: uuid.UUID = Query(...),
    business_id: Optional[uuid.UUID] = Query(None),
    stage: Optional[LeadStage] = Query(None),
    db: Session = Depends(get_db),
):
    return LeadService(db).list(owner_user_id, business_id, stage)


@router.patch("/{lead_id}", response_model=LeadRead)
def update_lead(lead_id: uuid.UUID, req: LeadUpdate, db: Session = Depends(get_db)):
    try:
        return LeadService(db).update(lead_id, req)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.delete("/{lead_id}", status_code=204)
def delete_lead(lead_id: uuid.UUID, db: Session = Depends(get_db)):
    try:
        LeadService(db).delete(lead_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/{lead_id}/task", response_model=TaskRead, status_code=201)
def create_task_from_lead(lead_id: uuid.UUID, req: CreateTaskFromLeadRequest, db: Session = Depends(get_db)):
    try:
        return LeadService(db).create_task_from_lead(
            lead_id,
            title=req.title,
            priority=req.priority,
            due_at=req.due_at,
            description=req.description,
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
