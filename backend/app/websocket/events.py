"""
Typed WebSocket event definitions for JARVIS v1.

All events share a common envelope: event_type, session_id, timestamp, payload.
"""

from __future__ import annotations
from datetime import datetime, timezone
from typing import Any, Dict, Optional
from pydantic import BaseModel, Field
import uuid


class JarvisEvent(BaseModel):
    """Base event envelope."""
    event_type: str
    session_id: uuid.UUID
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    payload: Dict[str, Any] = {}

    def to_json(self) -> str:
        return self.model_dump_json()


# ── Assistant text events ────────────────────────────────────────────────────

class AssistantPartialTextPayload(BaseModel):
    text: str
    token_index: Optional[int] = None


class AssistantFinalTextPayload(BaseModel):
    text: str
    agent_key: Optional[str] = None


class AssistantAudioReadyPayload(BaseModel):
    audio_url: Optional[str] = None   # local path or signed URL
    duration_seconds: Optional[float] = None


# ── Briefing events ──────────────────────────────────────────────────────────

class BriefingItemPayload(BaseModel):
    briefing_run_id: uuid.UUID
    item_id: uuid.UUID
    category: str
    title: str
    why_it_matters: str
    action_signal: Optional[str] = None
    urgency_score: float


# ── Operational events ────────────────────────────────────────────────────────

class TaskCreatedPayload(BaseModel):
    task_id: uuid.UUID
    title: str
    priority: str
    domain: str


class LeadUpdatedPayload(BaseModel):
    lead_id: uuid.UUID
    lead_name: Optional[str]
    stage: str
    next_action_at: Optional[str]


# ── Automation events ─────────────────────────────────────────────────────────

class AutomationPendingApprovalPayload(BaseModel):
    action_id: uuid.UUID
    action_type: str
    risk_level: str
    description: str
    input_payload: Optional[Dict[str, Any]] = None


class AutomationExecutedPayload(BaseModel):
    action_id: uuid.UUID
    action_type: str
    approval_status: str
    result_summary: Optional[str] = None


# ── Voice events ──────────────────────────────────────────────────────────────

class VoiceStateChangedPayload(BaseModel):
    state: str  # "idle" | "listening" | "processing" | "speaking"
    user_id: Optional[uuid.UUID] = None


class ScreenContextChangedPayload(BaseModel):
    active_app: Optional[str] = None
    context_hint: Optional[str] = None


# ── Event type constants ──────────────────────────────────────────────────────

class EventType:
    ASSISTANT_PARTIAL_TEXT = "assistant.partial_text"
    ASSISTANT_FINAL_TEXT = "assistant.final_text"
    ASSISTANT_AUDIO_READY = "assistant.audio_ready"
    BRIEFING_ITEM = "briefing.item"
    TASK_CREATED = "task.created"
    LEAD_UPDATED = "lead.updated"
    AUTOMATION_PENDING_APPROVAL = "automation.pending_approval"
    AUTOMATION_EXECUTED = "automation.executed"
    SCREEN_CONTEXT_CHANGED = "screen.context_changed"
    VOICE_STATE_CHANGED = "voice.state_changed"


def make_event(event_type: str, session_id: uuid.UUID, payload: Dict[str, Any]) -> JarvisEvent:
    return JarvisEvent(event_type=event_type, session_id=session_id, payload=payload)
