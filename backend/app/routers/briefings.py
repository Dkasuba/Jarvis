"""Briefing and check-in routes."""

import uuid
from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.briefing_service import BriefingService
from app.schemas.briefing import (
    BriefingGenerateRequest, BriefingGenerateResponse,
    BriefingTodayResponse,
    DailyCheckinRequest, DailyCheckinResponse, DailyCheckinCompleteRequest,
)

router = APIRouter(prefix="/briefings", tags=["briefings"])
checkin_router = APIRouter(prefix="/checkins", tags=["checkins"])


@router.post("/generate", response_model=BriefingGenerateResponse)
def generate_briefing(req: BriefingGenerateRequest, db: Session = Depends(get_db)):
    return BriefingService(db).generate(req.user_id, req.briefing_date, req.force_refresh)


@router.get("/today/{user_id}", response_model=BriefingTodayResponse)
def today_briefing(user_id: uuid.UUID, db: Session = Depends(get_db)):
    return BriefingService(db).get_today(user_id)


@checkin_router.post("/daily", response_model=DailyCheckinResponse)
def daily_checkin(req: DailyCheckinRequest, db: Session = Depends(get_db)):
    return BriefingService(db).daily_checkin(req.user_id, req.date)


@checkin_router.post("/daily/complete")
def daily_checkin_complete(req: DailyCheckinCompleteRequest, db: Session = Depends(get_db)):
    # Phase 1: Just acknowledge. Phase 2+: persist check-in record and update health log.
    return {"status": "acknowledged", "date": str(req.date), "user_id": str(req.user_id)}
