"""Auth and onboarding routes."""

import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.auth_service import AuthService
from app.schemas.identity import (
    SessionStartRequest, SessionStartResponse,
    IdentifySpeakerRequest, IdentifySpeakerResponse,
    OnboardingStatusResponse, OnboardingProfileRequest, OnboardingProfileResponse,
)

router = APIRouter(prefix="/auth", tags=["auth"])
onboarding_router = APIRouter(prefix="/onboarding", tags=["onboarding"])


@router.post("/session/start", response_model=SessionStartResponse)
def session_start(req: SessionStartRequest, db: Session = Depends(get_db)):
    try:
        return AuthService(db).start_session(req.user_id, req.session_type)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/identify-speaker", response_model=IdentifySpeakerResponse)
def identify_speaker(req: IdentifySpeakerRequest, db: Session = Depends(get_db)):
    return AuthService(db).identify_speaker(req.candidate_users)


@onboarding_router.get("/status/{user_id}", response_model=OnboardingStatusResponse)
def onboarding_status(user_id: uuid.UUID, db: Session = Depends(get_db)):
    return AuthService(db).get_onboarding_status(user_id)


@onboarding_router.post("/profile", response_model=OnboardingProfileResponse)
def onboarding_profile(req: OnboardingProfileRequest, db: Session = Depends(get_db)):
    result = AuthService(db).complete_onboarding_profile(req.model_dump())
    return OnboardingProfileResponse(**result)
