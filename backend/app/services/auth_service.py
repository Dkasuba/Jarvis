"""Authentication and session service."""

import uuid
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.models.identity import User, UserSession, UserPermission
from app.enums import SessionType, ActiveContext
from app.schemas.identity import (
    SessionStartResponse, UserBrief,
    IdentifySpeakerResponse, SpeakerOption
)


class AuthService:
    def __init__(self, db: Session):
        self.db = db

    def start_session(self, user_id: uuid.UUID, session_type: SessionType) -> SessionStartResponse:
        user = self.db.get(User, user_id)
        if not user:
            raise ValueError(f"User {user_id} not found")

        session = UserSession(
            user_id=user_id,
            session_type=session_type,
            active_context=ActiveContext.self_,
        )
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)

        perms = self.db.scalars(
            select(UserPermission).where(UserPermission.user_id == user_id)
        ).all()
        perm_keys = [p.permission_key for p in perms]

        return SessionStartResponse(
            session_id=session.id,
            user=UserBrief(id=user.id, first_name=user.first_name, role=user.role),
            permissions=perm_keys,
            active_context=ActiveContext.self_,
        )

    def identify_speaker(self, candidate_user_ids: List[uuid.UUID]) -> IdentifySpeakerResponse:
        options = []
        for uid in candidate_user_ids:
            user = self.db.get(User, uid)
            if user:
                label = "Me" if len(candidate_user_ids) == 1 else user.first_name
                options.append(SpeakerOption(user_id=user.id, label=label))

        return IdentifySpeakerResponse(
            requires_confirmation=(len(options) > 1),
            options=options,
        )

    def get_onboarding_status(self, user_id: uuid.UUID) -> dict:
        from app.models.identity import UserProfile, VoiceProfile
        from app.models.health import HealthProfile
        from app.models.finance import Goal, Debt
        from app.models.research import BriefingRun

        profile = self.db.get(UserProfile, user_id)
        health_profile = self.db.get(HealthProfile, user_id)
        voice_profile = self.db.scalars(
            select(VoiceProfile).where(VoiceProfile.user_id == user_id)
        ).first()
        goals = self.db.scalars(
            select(Goal).where(Goal.owner_user_id == user_id)
        ).all()
        debts = self.db.scalars(
            select(Debt).where(Debt.owner_user_id == user_id)
        ).all()
        briefings = self.db.scalars(
            select(BriefingRun).where(BriefingRun.user_id == user_id)
        ).all()

        return {
            "user_id": user_id,
            "profile_complete": profile is not None,
            "health_profile_complete": health_profile is not None,
            "voice_profile_complete": voice_profile is not None,
            "goals_set": len(goals) > 0,
            "debts_entered": len(debts) > 0,
            "first_briefing_run": len(briefings) > 0,
        }

    def complete_onboarding_profile(self, data: dict) -> dict:
        from app.models.identity import UserProfile
        from app.models.health import HealthProfile

        user_id = data["user_id"]
        profile = self.db.get(UserProfile, user_id)
        if not profile:
            profile = UserProfile(user_id=user_id)
            self.db.add(profile)

        if data.get("height_inches") is not None:
            profile.height_inches = data["height_inches"]
        if data.get("current_weight_lbs") is not None:
            profile.current_weight_lbs = data["current_weight_lbs"]
        if data.get("target_weight_lbs") is not None:
            profile.target_weight_lbs = data["target_weight_lbs"]
        if data.get("locale_state"):
            profile.locale_state = data["locale_state"]
        if data.get("locale_city"):
            profile.locale_city = data["locale_city"]
        if data.get("notes"):
            profile.notes = data["notes"]

        # Mirror health fields to HealthProfile
        hp = self.db.get(HealthProfile, user_id)
        if not hp:
            hp = HealthProfile(user_id=user_id)
            self.db.add(hp)

        if data.get("training_frequency_per_week") is not None:
            hp.training_frequency_per_week = data["training_frequency_per_week"]
        if data.get("training_style"):
            hp.training_style = data["training_style"]
        if data.get("eating_style"):
            hp.eating_style = data["eating_style"]

        self.db.commit()
        return {"user_id": str(user_id), "message": "Profile updated successfully"}
