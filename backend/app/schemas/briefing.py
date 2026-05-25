"""Pydantic schemas for briefings, check-ins, and research."""

from __future__ import annotations
import uuid
from datetime import date, datetime
from typing import Optional, List, Any, Dict
from pydantic import BaseModel, Field

from app.enums import BriefingStatus, BriefingCategory


# ── Briefings ─────────────────────────────────────────────────────────────────

class BriefingGenerateRequest(BaseModel):
    user_id: uuid.UUID
    briefing_date: date = Field(default_factory=date.today)
    force_refresh: bool = False


class BriefingItemRead(BaseModel):
    id: uuid.UUID
    category: BriefingCategory
    title: str
    why_it_matters: str
    action_signal: Optional[str] = None
    urgency_score: float
    source_url: Optional[str] = None

    model_config = {"from_attributes": True}


class BriefingGenerateResponse(BaseModel):
    briefing_run_id: uuid.UUID
    status: BriefingStatus
    summary_text: Optional[str] = None
    items: List[BriefingItemRead] = []


class BriefingTodayResponse(BaseModel):
    briefing_run_id: Optional[uuid.UUID] = None
    briefing_date: date
    status: Optional[BriefingStatus] = None
    summary_text: Optional[str] = None
    items: List[BriefingItemRead] = []
    generated_at: Optional[datetime] = None


# ── Daily Check-in ────────────────────────────────────────────────────────────

class DailyCheckinRequest(BaseModel):
    user_id: uuid.UUID
    date: date = Field(default_factory=date.today)


class FinanceCheckinSummary(BaseModel):
    net_worth: Optional[float] = None
    total_debt: Optional[float] = None
    total_assets: Optional[float] = None
    cash_on_hand: Optional[float] = None
    debt_payoff_progress: Optional[str] = None


class HealthCheckinSummary(BaseModel):
    current_weight_lbs: Optional[float] = None
    target_weight_lbs: Optional[float] = None
    weight_delta: Optional[float] = None
    workout_logged_today: bool = False
    calories_logged_today: Optional[int] = None
    protein_logged_today: Optional[int] = None
    sleep_last_night: Optional[float] = None
    active_habit_streaks: Dict[str, int] = {}


class ConsistencyStatus(BaseModel):
    overall_score: Optional[float] = None
    habits_completed_today: int = 0
    habits_total_active: int = 0
    minimum_viable_actions: List[str] = []


class RecommendedFocus(BaseModel):
    business: str = ""
    health: str = ""


class TaskBrief(BaseModel):
    id: uuid.UUID
    title: str
    priority: str
    status: str
    due_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class LeadFollowupBrief(BaseModel):
    id: uuid.UUID
    lead_name: Optional[str]
    stage: str
    next_action_at: Optional[datetime]
    product_interest: Optional[str]

    model_config = {"from_attributes": True}


class DailyCheckinResponse(BaseModel):
    finance: FinanceCheckinSummary
    health: HealthCheckinSummary
    tasks: List[TaskBrief]
    lead_followups: List[LeadFollowupBrief]
    consistency_status: ConsistencyStatus
    recommended_focus: RecommendedFocus


class DailyCheckinCompleteRequest(BaseModel):
    user_id: uuid.UUID
    date: date
    notes: Optional[str] = None
    health_log: Optional[Dict[str, Any]] = None
