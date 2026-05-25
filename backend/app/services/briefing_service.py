"""Morning briefing and daily check-in service.

Phase 1: Generates placeholder/mock briefing content.
Phase 5+: Wire in real agent calls (Perplexity, Claude, RSS parsing).
"""

import uuid
from datetime import date, datetime, timezone
from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import select, and_, func

from app.models.research import BriefingRun, BriefingItem, Source
from app.models.business import Lead, Task
from app.models.finance import Debt, Asset, FinanceSnapshot
from app.models.health import HealthProfile, HealthLog, Habit, HabitLog
from app.models.identity import UserProfile
from app.enums import BriefingStatus, BriefingType, BriefingCategory, TaskStatus, LeadStage
from app.schemas.briefing import (
    BriefingGenerateResponse, BriefingItemRead, BriefingTodayResponse,
    DailyCheckinResponse, FinanceCheckinSummary, HealthCheckinSummary,
    ConsistencyStatus, RecommendedFocus, TaskBrief, LeadFollowupBrief,
)


# Starter briefing categories to generate one item each for Phase 1
_STARTER_BRIEFING_ITEMS = [
    dict(
        category=BriefingCategory.macro,
        title="Global Markets Overnight Summary",
        why_it_matters="Macro conditions directly affect consumer confidence and capital availability for solar sales and future real-estate moves.",
        action_signal="Monitor Fed commentary this week for rate signals.",
        urgency_score=6.5,
    ),
    dict(
        category=BriefingCategory.solar,
        title="Solar Incentive Policy Update — Florida",
        why_it_matters="Net metering changes or ITC extensions directly affect your pitch ROI and close rates.",
        action_signal="Confirm current net metering terms with your company before this week's appointments.",
        urgency_score=8.0,
    ),
    dict(
        category=BriefingCategory.real_estate,
        title="Florida Creative Finance Market Conditions",
        why_it_matters="Mortgage rates and seller motivation levels shape which creative structures are viable right now.",
        action_signal="Focus prospecting on FSBOs and aged listings where seller carry is more likely.",
        urgency_score=7.0,
    ),
    dict(
        category=BriefingCategory.ai,
        title="AI Automation Opportunity in Home Services",
        why_it_matters="AI-powered lead follow-up tools are cutting response latency from hours to minutes in top solar shops.",
        action_signal="Evaluate a 30-day trial of an AI-powered dialer or CRM automation for your pipeline.",
        urgency_score=5.5,
    ),
    dict(
        category=BriefingCategory.finance,
        title="Debt Avalanche Progress Check",
        why_it_matters="Your highest-rate cards (CC1–CC3) are the biggest drag on net-worth trajectory. Every extra dollar matters.",
        action_signal="Redirect any commission overage this week to the highest-APR card.",
        urgency_score=9.0,
    ),
]


class BriefingService:
    def __init__(self, db: Session):
        self.db = db

    def generate(self, user_id: uuid.UUID, briefing_date: date, force_refresh: bool = False) -> BriefingGenerateResponse:
        # Check for existing run
        existing = self.db.scalars(
            select(BriefingRun).where(
                and_(
                    BriefingRun.user_id == user_id,
                    BriefingRun.briefing_date == briefing_date,
                    BriefingRun.briefing_type == BriefingType.morning_intelligence,
                )
            )
        ).first()

        if existing and not force_refresh:
            items = self.db.scalars(
                select(BriefingItem).where(BriefingItem.briefing_run_id == existing.id)
                .order_by(BriefingItem.urgency_score.desc())
            ).all()
            return BriefingGenerateResponse(
                briefing_run_id=existing.id,
                status=existing.status,
                summary_text=existing.summary_text,
                items=[BriefingItemRead.model_validate(i) for i in items],
            )

        # Create or reset the run
        if existing and force_refresh:
            self.db.delete(existing)
            self.db.flush()

        run = BriefingRun(
            user_id=user_id,
            briefing_date=briefing_date,
            briefing_type=BriefingType.morning_intelligence,
            status=BriefingStatus.pending,
        )
        self.db.add(run)
        self.db.flush()

        # Generate placeholder items (Phase 1 — replace with real agent calls in Phase 5+)
        item_models = []
        for item_data in _STARTER_BRIEFING_ITEMS:
            item = BriefingItem(briefing_run_id=run.id, **item_data)
            self.db.add(item)
            item_models.append(item)

        # Build summary text (Phase 1: canned intro)
        summary = (
            f"Good morning. Here is your JARVIS intelligence brief for {briefing_date.strftime('%A, %B %d')}. "
            "I've identified five items worth your attention today across markets, solar, real estate, AI, and your debt trajectory. "
            "Stand by for your daily check-in."
        )
        run.summary_text = summary
        run.status = BriefingStatus.completed
        run.total_duration_seconds = 130

        self.db.commit()
        self.db.refresh(run)
        for i in item_models:
            self.db.refresh(i)

        return BriefingGenerateResponse(
            briefing_run_id=run.id,
            status=run.status,
            summary_text=run.summary_text,
            items=[BriefingItemRead.model_validate(i) for i in item_models],
        )

    def get_today(self, user_id: uuid.UUID) -> BriefingTodayResponse:
        today = date.today()
        run = self.db.scalars(
            select(BriefingRun).where(
                and_(
                    BriefingRun.user_id == user_id,
                    BriefingRun.briefing_date == today,
                    BriefingRun.briefing_type == BriefingType.morning_intelligence,
                )
            )
        ).first()

        if not run:
            return BriefingTodayResponse(
                briefing_date=today,
                status=None,
                items=[],
            )

        items = self.db.scalars(
            select(BriefingItem).where(BriefingItem.briefing_run_id == run.id)
            .order_by(BriefingItem.urgency_score.desc())
        ).all()

        return BriefingTodayResponse(
            briefing_run_id=run.id,
            briefing_date=run.briefing_date,
            status=run.status,
            summary_text=run.summary_text,
            items=[BriefingItemRead.model_validate(i) for i in items],
            generated_at=run.created_at,
        )

    def daily_checkin(self, user_id: uuid.UUID, checkin_date: date) -> DailyCheckinResponse:
        # Finance summary
        debts = self.db.scalars(select(Debt).where(and_(Debt.owner_user_id == user_id, Debt.status == "open"))).all()
        assets = self.db.scalars(select(Asset).where(Asset.owner_user_id == user_id)).all()
        total_debt = float(sum(d.current_balance for d in debts))
        total_assets = float(sum(a.estimated_value for a in assets))
        net_worth = total_assets - total_debt

        finance = FinanceCheckinSummary(
            net_worth=round(net_worth, 2),
            total_debt=round(total_debt, 2),
            total_assets=round(total_assets, 2),
            debt_payoff_progress=f"${total_debt:,.0f} remaining across {len(debts)} debts",
        )

        # Health summary
        profile = self.db.get(UserProfile, user_id)
        health_profile = self.db.get(HealthProfile, user_id)  # noqa: F821
        log_today = self.db.scalars(
            select(HealthLog).where(and_(HealthLog.user_id == user_id, HealthLog.log_date == checkin_date))
        ).first()

        # Habit streaks (simplified: count logs in last 7 days per habit)
        active_habits = self.db.scalars(
            select(Habit).where(and_(Habit.user_id == user_id, Habit.is_active == True))  # noqa: E712
        ).all()
        habits_done_today = 0
        streak_map = {}
        for habit in active_habits:
            recent = self.db.scalars(
                select(HabitLog).where(
                    HabitLog.habit_id == habit.id
                ).order_by(HabitLog.completed_at.desc()).limit(7)
            ).all()
            streak = len(recent)
            streak_map[habit.title] = streak
            if recent and recent[0].completed_at.date() == checkin_date:
                habits_done_today += 1

        health = HealthCheckinSummary(
            current_weight_lbs=float(profile.current_weight_lbs) if profile and profile.current_weight_lbs else None,
            target_weight_lbs=float(profile.target_weight_lbs) if profile and profile.target_weight_lbs else None,
            weight_delta=(
                round(float(profile.current_weight_lbs) - float(profile.target_weight_lbs), 1)
                if profile and profile.current_weight_lbs and profile.target_weight_lbs else None
            ),
            workout_logged_today=bool(log_today and log_today.workout_type),
            calories_logged_today=log_today.calories if log_today else None,
            protein_logged_today=log_today.protein_grams if log_today else None,
            sleep_last_night=float(log_today.sleep_hours) if log_today and log_today.sleep_hours else None,
            active_habit_streaks=streak_map,
        )

        # Tasks due today or overdue
        tasks = self.db.scalars(
            select(Task).where(
                and_(
                    Task.owner_user_id == user_id,
                    Task.status.in_([TaskStatus.open, TaskStatus.in_progress]),
                    Task.is_deleted == False,  # noqa: E712
                )
            ).order_by(Task.priority.desc(), Task.due_at.asc()).limit(10)
        ).all()

        # Lead follow-ups due
        leads = self.db.scalars(
            select(Lead).where(
                and_(
                    Lead.owner_user_id == user_id,
                    Lead.stage.not_in([LeadStage.closed_won, LeadStage.closed_lost]),
                    Lead.is_deleted == False,  # noqa: E712
                )
            ).order_by(Lead.next_action_at.asc()).limit(5)
        ).all()

        consistency = ConsistencyStatus(
            overall_score=round((habits_done_today / max(len(active_habits), 1)) * 10, 1),
            habits_completed_today=habits_done_today,
            habits_total_active=len(active_habits),
            minimum_viable_actions=[
                h.minimum_action for h in active_habits if h.minimum_action
            ][:3],
        )

        focus = RecommendedFocus(
            business="Close your highest-value open lead today. Follow up within 2 hours of any new appointment.",
            health="Hit your protein target. Even if the workout skips, get your grams in.",
        )

        return DailyCheckinResponse(
            finance=finance,
            health=health,
            tasks=[TaskBrief.model_validate(t) for t in tasks],
            lead_followups=[LeadFollowupBrief.model_validate(l) for l in leads],
            consistency_status=consistency,
            recommended_focus=focus,
        )
