"""Pydantic schemas for leads, tasks, and businesses."""

from __future__ import annotations
import uuid
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel

from app.enums import LeadSource, LeadStage, TaskDomain, TaskPriority, TaskStatus, TaskCreatedBy


# ── Leads ─────────────────────────────────────────────────────────────────────

class LeadCreate(BaseModel):
    owner_user_id: uuid.UUID
    business_id: uuid.UUID
    source: LeadSource = LeadSource.manual
    lead_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    product_interest: Optional[str] = None
    estimated_value: Optional[float] = None
    next_action_at: Optional[datetime] = None
    notes: Optional[str] = None


class LeadUpdate(BaseModel):
    stage: Optional[LeadStage] = None
    lead_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    product_interest: Optional[str] = None
    estimated_value: Optional[float] = None
    next_action_at: Optional[datetime] = None
    notes: Optional[str] = None


class LeadRead(BaseModel):
    id: uuid.UUID
    business_id: uuid.UUID
    owner_user_id: uuid.UUID
    source: LeadSource
    lead_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    product_interest: Optional[str] = None
    stage: LeadStage
    estimated_value: Optional[float] = None
    next_action_at: Optional[datetime] = None
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class CreateTaskFromLeadRequest(BaseModel):
    title: Optional[str] = None  # Auto-generated if None
    priority: TaskPriority = TaskPriority.high
    due_at: Optional[datetime] = None
    description: Optional[str] = None


# ── Tasks ─────────────────────────────────────────────────────────────────────

class TaskCreate(BaseModel):
    owner_user_id: uuid.UUID
    business_id: Optional[uuid.UUID] = None
    lead_id: Optional[uuid.UUID] = None
    title: str
    description: Optional[str] = None
    task_domain: TaskDomain = TaskDomain.business
    priority: TaskPriority = TaskPriority.medium
    due_at: Optional[datetime] = None
    created_by_type: TaskCreatedBy = TaskCreatedBy.user


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None
    due_at: Optional[datetime] = None


class TaskRead(BaseModel):
    id: uuid.UUID
    owner_user_id: uuid.UUID
    business_id: Optional[uuid.UUID] = None
    lead_id: Optional[uuid.UUID] = None
    title: str
    description: Optional[str] = None
    task_domain: TaskDomain
    priority: TaskPriority
    status: TaskStatus
    due_at: Optional[datetime] = None
    created_by_type: TaskCreatedBy
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ── Finance ───────────────────────────────────────────────────────────────────

class DebtCreate(BaseModel):
    owner_user_id: uuid.UUID
    debt_name: str
    debt_type: str
    secured_flag: bool = False
    current_balance: float
    minimum_payment: Optional[float] = None
    interest_rate_apr: Optional[float] = None


class DebtRead(BaseModel):
    id: uuid.UUID
    owner_user_id: uuid.UUID
    debt_name: str
    debt_type: str
    secured_flag: bool
    current_balance: float
    minimum_payment: Optional[float]
    interest_rate_apr: Optional[float]
    status: str
    updated_at: datetime

    model_config = {"from_attributes": True}


class AssetCreate(BaseModel):
    owner_user_id: uuid.UUID
    asset_name: str
    asset_type: str
    estimated_value: float


class AssetRead(BaseModel):
    id: uuid.UUID
    owner_user_id: uuid.UUID
    asset_name: str
    asset_type: str
    estimated_value: float
    updated_at: datetime

    model_config = {"from_attributes": True}


class FinanceSummaryResponse(BaseModel):
    user_id: uuid.UUID
    net_worth: float
    total_debt: float
    total_assets: float
    debts: List[DebtRead]
    assets: List[AssetRead]
    goals_finance: List[dict]
    last_snapshot_date: Optional[str] = None


class SnapshotCreate(BaseModel):
    owner_user_id: uuid.UUID
    net_worth: Optional[float] = None
    total_debt: Optional[float] = None
    total_assets: Optional[float] = None
    cash_on_hand: Optional[float] = None
    notes: Optional[str] = None


# ── Health ────────────────────────────────────────────────────────────────────

class HealthLogCreate(BaseModel):
    user_id: uuid.UUID
    log_date: Optional[str] = None  # ISO date string; defaults to today
    weight_lbs: Optional[float] = None
    workout_type: Optional[str] = None
    workout_minutes: Optional[int] = None
    calories: Optional[int] = None
    protein_grams: Optional[int] = None
    sleep_hours: Optional[float] = None
    notes: Optional[str] = None


class HealthLogRead(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    log_date: str
    weight_lbs: Optional[float]
    workout_type: Optional[str]
    workout_minutes: Optional[int]
    calories: Optional[int]
    protein_grams: Optional[int]
    sleep_hours: Optional[float]
    notes: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


class HabitCreate(BaseModel):
    user_id: uuid.UUID
    domain: str
    title: str
    trigger_text: Optional[str] = None
    minimum_action: Optional[str] = None
    target_frequency: str = "daily"


class HabitRead(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    domain: str
    title: str
    trigger_text: Optional[str]
    minimum_action: Optional[str]
    target_frequency: str
    is_active: bool

    model_config = {"from_attributes": True}
