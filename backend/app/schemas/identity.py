"""Pydantic schemas for identity and session flows."""

from __future__ import annotations
import uuid
from datetime import datetime, time
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field

from app.enums import UserRole, SessionType, ActiveContext, PermissionLevel, TtsProvider, HumorStyle


# ── Session ──────────────────────────────────────────────────────────────────

class SessionStartRequest(BaseModel):
    user_id: uuid.UUID
    session_type: SessionType = SessionType.browser


class UserBrief(BaseModel):
    id: uuid.UUID
    first_name: str
    role: UserRole

    model_config = {"from_attributes": True}


class SessionStartResponse(BaseModel):
    session_id: uuid.UUID
    user: UserBrief
    permissions: List[str]
    active_context: ActiveContext


class IdentifySpeakerRequest(BaseModel):
    prompt_mode: str = "voice_or_ui"
    candidate_users: List[uuid.UUID]


class SpeakerOption(BaseModel):
    user_id: uuid.UUID
    label: str


class IdentifySpeakerResponse(BaseModel):
    requires_confirmation: bool
    options: List[SpeakerOption]


# ── User ─────────────────────────────────────────────────────────────────────

class UserRead(BaseModel):
    id: uuid.UUID
    household_id: uuid.UUID
    first_name: str
    role: UserRole
    email: Optional[str] = None
    is_active: bool
    preferred_wake_prompt: Optional[str] = None
    morning_window_start: Optional[time] = None
    morning_window_end: Optional[time] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ── Onboarding ───────────────────────────────────────────────────────────────

class OnboardingStatusResponse(BaseModel):
    user_id: uuid.UUID
    profile_complete: bool
    health_profile_complete: bool
    voice_profile_complete: bool
    goals_set: bool
    debts_entered: bool
    first_briefing_run: bool


class OnboardingProfileRequest(BaseModel):
    user_id: uuid.UUID
    height_inches: Optional[int] = None
    current_weight_lbs: Optional[float] = None
    target_weight_lbs: Optional[float] = None
    training_frequency_per_week: Optional[int] = None
    training_style: Optional[str] = None
    eating_style: Optional[str] = None
    locale_state: Optional[str] = None
    locale_city: Optional[str] = None
    notes: Optional[str] = None


class OnboardingProfileResponse(BaseModel):
    user_id: uuid.UUID
    message: str
