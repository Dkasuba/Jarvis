"""
JARVIS v1 seed data.
Run: cd backend && python -m seed.seed
Idempotent — checks for existing household before inserting.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import uuid
from datetime import date, time, datetime, timezone
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.config import settings
from app.database import Base
from app.models import *  # noqa: F401, F403 — import all models so Base knows about them
from app.enums import (
    UserRole, BusinessType, BusinessStatus,
    DebtType, AssetType, GoalDomain, GoalStatus,
    HabitDomain, HabitFrequency,
    PermissionLevel, TtsProvider, HumorStyle,
    AutomationMode, SessionType, ActiveContext
)

# ─── Fixed UUIDs for reproducible seeding ────────────────────────────────────
HOUSEHOLD_ID     = uuid.UUID("00000000-0000-0000-0000-000000000001")
DUSTIN_ID        = uuid.UUID("00000000-0000-0000-0000-000000000010")
ABI_ID           = uuid.UUID("00000000-0000-0000-0000-000000000011")
SOLAR_BIZ_ID     = uuid.UUID("00000000-0000-0000-0000-000000000020")
EBAY_BIZ_ID      = uuid.UUID("00000000-0000-0000-0000-000000000021")
ETSY_BIZ_ID      = uuid.UUID("00000000-0000-0000-0000-000000000022")


def seed(db: Session) -> None:
    # ── Guard: skip if already seeded ────────────────────────────────────────
    from app.models.identity import Household
    existing = db.get(Household, HOUSEHOLD_ID)
    if existing:
        print("Seed data already present — skipping.")
        return

    print("Seeding JARVIS v1...")

    # ── 1. Household ──────────────────────────────────────────────────────────
    from app.models.identity import Household, User, UserProfile, UserPermission, VoiceProfile
    from app.models.health import HealthProfile, Habit
    from app.models.business import Business
    from app.models.finance import Debt, Asset, Goal
    from app.models.agents import Agent, AutomationPolicy
    from app.models.research import Source, DoctrineProfile

    household = Household(id=HOUSEHOLD_ID, name="Oakstone Household", timezone="America/New_York")
    db.add(household)
    db.flush()

    # ── 2. Users ──────────────────────────────────────────────────────────────
    dustin = User(
        id=DUSTIN_ID,
        household_id=HOUSEHOLD_ID,
        first_name="Dustin",
        role=UserRole.owner,
        email="dustin@oakstonehomesolutions.com",
        is_active=True,
        preferred_wake_prompt="Wake up daddy's home",
        morning_window_start=time(7, 0),
        morning_window_end=time(9, 0),
    )
    abi = User(
        id=ABI_ID,
        household_id=HOUSEHOLD_ID,
        first_name="Abi",
        role=UserRole.partner,
        is_active=True,
        preferred_wake_prompt="Wake up momma's home",
        morning_window_start=time(8, 0),
        morning_window_end=time(10, 0),
    )
    db.add_all([dustin, abi])
    db.flush()

    # ── 3. User profiles ──────────────────────────────────────────────────────
    dustin_profile = UserProfile(
        user_id=DUSTIN_ID,
        height_inches=67,          # 5'7"
        current_weight_lbs=230.0,
        target_weight_lbs=200.0,
        preferred_briefing_days=[0, 1, 2, 3, 4, 5, 6],
        locale_state="Florida",
        notes="Solar sales rep. Expanding into real estate. Focused on debt payoff and first rental acquisition.",
    )
    abi_profile = UserProfile(
        user_id=ABI_ID,
        preferred_briefing_days=[0, 1, 2, 3, 4, 5, 6],
        locale_state="Florida",
        notes="eBay arbitrage and Etsy digital products. Multiple digital income streams.",
    )
    db.add_all([dustin_profile, abi_profile])
    db.flush()

    # ── 4. Health profiles ────────────────────────────────────────────────────
    dustin_health = HealthProfile(
        user_id=DUSTIN_ID,
        training_frequency_per_week=4,
        training_style="HIIT + weights (CrossFit-style, functional fitness)",
        eating_style="2 larger meals + snacks, macro-based",
        calorie_target=2200,
        protein_target_grams=200,
        sleep_target_hours=7.5,
    )
    db.add(dustin_health)
    db.flush()

    # ── 5. Voice profiles ─────────────────────────────────────────────────────
    dustin_voice = VoiceProfile(
        user_id=DUSTIN_ID,
        wake_phrase_primary="Jarvis",
        wake_phrase_secondary="Wake up daddy's home",
        tts_provider=TtsProvider.elevenlabs,
        tts_voice_id=None,   # Set after ElevenLabs account/voice selection
        humor_style=HumorStyle.dry,
        accent_style="british_sophisticated",
    )
    abi_voice = VoiceProfile(
        user_id=ABI_ID,
        wake_phrase_primary="Jarvis",
        wake_phrase_secondary="Wake up momma's home",
        tts_provider=TtsProvider.elevenlabs,
        humor_style=HumorStyle.dry,
        accent_style="british_sophisticated",
    )
    db.add_all([dustin_voice, abi_voice])
    db.flush()

    # ── 6. Permissions — Dustin gets full owner access ────────────────────────
    dustin_perms = [
        ("finance.view_all", PermissionLevel.allow),
        ("finance.edit", PermissionLevel.allow),
        ("business.view_all", PermissionLevel.allow),
        ("business.edit", PermissionLevel.allow),
        ("health.view_own", PermissionLevel.allow),
        ("health.edit_own", PermissionLevel.allow),
        ("real_estate.strategy_query", PermissionLevel.allow),
        ("desktop.open_apps", PermissionLevel.prompt),
        ("desktop.search_files", PermissionLevel.prompt),
        ("automation.approve_supervised", PermissionLevel.allow),
        ("leads.view_own", PermissionLevel.allow),
        ("leads.edit_own", PermissionLevel.allow),
        ("admin.full", PermissionLevel.allow),
    ]
    abi_perms = [
        ("finance.view_shared", PermissionLevel.allow),
        ("business.view_own", PermissionLevel.allow),
        ("business.edit_own", PermissionLevel.allow),
        ("health.view_own", PermissionLevel.allow),
        ("health.edit_own", PermissionLevel.allow),
        ("leads.view_own", PermissionLevel.allow),
        ("leads.edit_own", PermissionLevel.allow),
    ]
    for key, level in dustin_perms:
        db.add(UserPermission(user_id=DUSTIN_ID, permission_key=key, permission_level=level))
    for key, level in abi_perms:
        db.add(UserPermission(user_id=ABI_ID, permission_key=key, permission_level=level))
    db.flush()

    # ── 7. Businesses ─────────────────────────────────────────────────────────
    solar = Business(
        id=SOLAR_BIZ_ID,
        household_id=HOUSEHOLD_ID,
        owner_user_id=DUSTIN_ID,
        name="Dustin Solar Sales",
        business_type=BusinessType.solar_sales,
        status=BusinessStatus.active,
        description="Door-to-door residential solar sales. Expanding into roofing.",
    )
    ebay = Business(
        id=EBAY_BIZ_ID,
        household_id=HOUSEHOLD_ID,
        owner_user_id=ABI_ID,
        name="Abi eBay Arbitrage",
        business_type=BusinessType.ebay_arbitrage,
        status=BusinessStatus.active,
        description="Retail arbitrage and reselling via eBay.",
    )
    etsy = Business(
        id=ETSY_BIZ_ID,
        household_id=HOUSEHOLD_ID,
        owner_user_id=ABI_ID,
        name="Abi Digital Products",
        business_type=BusinessType.etsy,
        status=BusinessStatus.active,
        description="Etsy digital products and multiple digital income streams.",
    )
    db.add_all([solar, ebay, etsy])
    db.flush()

    # ── 8. Dustin's debts (per project brief) ─────────────────────────────────
    debts = [
        Debt(owner_user_id=DUSTIN_ID, debt_name="Truck Loan", debt_type=DebtType.auto,
             secured_flag=True, current_balance=12000.00, interest_rate_apr=7.9),
        Debt(owner_user_id=DUSTIN_ID, debt_name="Car Loan", debt_type=DebtType.auto,
             secured_flag=True, current_balance=2000.00, interest_rate_apr=9.5),
        Debt(owner_user_id=DUSTIN_ID, debt_name="Credit Card 1", debt_type=DebtType.credit_card,
             secured_flag=False, current_balance=5000.00, minimum_payment=150.00, interest_rate_apr=26.99),
        Debt(owner_user_id=DUSTIN_ID, debt_name="Credit Card 2", debt_type=DebtType.credit_card,
             secured_flag=False, current_balance=2500.00, minimum_payment=75.00, interest_rate_apr=24.99),
        Debt(owner_user_id=DUSTIN_ID, debt_name="Credit Card 3", debt_type=DebtType.credit_card,
             secured_flag=False, current_balance=2000.00, minimum_payment=60.00, interest_rate_apr=22.99),
    ]
    db.add_all(debts)
    db.flush()

    # ── 9. Dustin's assets ────────────────────────────────────────────────────
    assets = [
        Asset(owner_user_id=DUSTIN_ID, asset_name="Truck (estimated)", asset_type=AssetType.vehicle, estimated_value=14000.0),
        Asset(owner_user_id=DUSTIN_ID, asset_name="Car (estimated)", asset_type=AssetType.vehicle, estimated_value=3500.0),
        Asset(owner_user_id=DUSTIN_ID, asset_name="Cash / Checking", asset_type=AssetType.cash, estimated_value=500.0),
    ]
    db.add_all(assets)
    db.flush()

    # ── 10. Goals ─────────────────────────────────────────────────────────────
    goals = [
        Goal(
            owner_user_id=DUSTIN_ID,
            domain=GoalDomain.finance,
            goal_key="net_worth",
            target_value=100000.00,
            target_unit="usd",
            target_date=date(2027, 5, 24),  # 12 months
            current_value=-2500.00,
            status=GoalStatus.active,
        ),
        Goal(
            owner_user_id=DUSTIN_ID,
            domain=GoalDomain.real_estate,
            goal_key="first_florida_rental",
            target_value=1,
            target_unit="count",
            target_date=date(2027, 5, 24),
            current_value=0,
            status=GoalStatus.active,
        ),
        Goal(
            owner_user_id=DUSTIN_ID,
            domain=GoalDomain.health,
            goal_key="weight_loss",
            target_value=200.0,
            target_unit="lbs",
            target_date=date(2027, 5, 24),
            current_value=230.0,
            status=GoalStatus.active,
        ),
    ]
    db.add_all(goals)
    db.flush()

    # ── 11. Habits ────────────────────────────────────────────────────────────
    habits = [
        Habit(
            user_id=DUSTIN_ID,
            domain=HabitDomain.health,
            title="Morning workout",
            trigger_text="When I wake up and drink my coffee",
            minimum_action="10 minutes of movement — even just a walk",
            target_frequency=HabitFrequency.daily,
        ),
        Habit(
            user_id=DUSTIN_ID,
            domain=HabitDomain.health,
            title="Hit protein target",
            trigger_text="After each meal",
            minimum_action="Eat 1 high-protein meal (50g+)",
            target_frequency=HabitFrequency.daily,
        ),
        Habit(
            user_id=DUSTIN_ID,
            domain=HabitDomain.business,
            title="Lead follow-up block",
            trigger_text="Every day at 9am",
            minimum_action="Call or text at least 1 open lead",
            target_frequency=HabitFrequency.weekdays,
        ),
        Habit(
            user_id=DUSTIN_ID,
            domain=HabitDomain.finance,
            title="Track daily spending",
            trigger_text="Before bed",
            minimum_action="Log any non-recurring expense",
            target_frequency=HabitFrequency.daily,
        ),
        Habit(
            user_id=DUSTIN_ID,
            domain=HabitDomain.planning,
            title="JARVIS morning brief",
            trigger_text="When I sit down at the desk",
            minimum_action="Listen to the morning intelligence brief",
            target_frequency=HabitFrequency.daily,
        ),
    ]
    db.add_all(habits)
    db.flush()

    # ── 12. Trusted sources ───────────────────────────────────────────────────
    sources_data = [
        dict(source_name="Morning Brew", source_url="https://www.morningbrew.com", source_type="news", domain_category="macro", trust_score=7.5),
        dict(source_name="Bloomberg Markets", source_url="https://www.bloomberg.com/markets", source_type="news", domain_category="macro", trust_score=9.0),
        dict(source_name="Solar Power World", source_url="https://www.solarpowerworldonline.com", source_type="news", domain_category="solar", trust_score=8.5),
        dict(source_name="BiggerPockets", source_url="https://www.biggerpockets.com", source_type="blog", domain_category="real_estate", trust_score=8.0),
        dict(source_name="Florida Realtors Market Data", source_url="https://www.floridarealtors.org/tools-research/reports", source_type="publication", domain_category="real_estate", trust_score=9.0),
        dict(source_name="TechCrunch AI", source_url="https://techcrunch.com/category/artificial-intelligence/", source_type="news", domain_category="ai", trust_score=7.5),
        dict(source_name="eBay Seller News", source_url="https://community.ebay.com/t5/Announcements/bg-p/Announcements", source_type="news", domain_category="ecommerce", trust_score=8.0),
    ]
    for s in sources_data:
        db.add(Source(**s))
    db.flush()

    # ── 13. Doctrine profiles ─────────────────────────────────────────────────
    doctrines = [
        DoctrineProfile(
            user_id=DUSTIN_ID, domain="finance",
            doctrine_name="Profit First",
            doctrine_summary="Allocate revenue to profit, owner pay, tax, and operating accounts first. Never let operating costs consume all income. Apply to commission income from solar.",
            is_active=True,
        ),
        DoctrineProfile(
            user_id=DUSTIN_ID, domain="finance",
            doctrine_name="Buffett-style capital discipline",
            doctrine_summary="Avoid consumer debt. Pay off high-APR cards before any discretionary spending. Net worth grows fastest when liabilities shrink. Be patient on asset acquisition.",
            is_active=True,
        ),
        DoctrineProfile(
            user_id=DUSTIN_ID, domain="real_estate",
            doctrine_name="Creative Finance Florida Strategy",
            doctrine_summary="Target Florida SFRs under $250k. Prioritize seller finance, subject-to, lease options, and private money over conventional loans. Focus on DSCR properties in growth corridors. Avoid over-leveraged deals. Build relationships with motivated sellers via door-to-door network.",
            is_active=True,
        ),
        DoctrineProfile(
            user_id=DUSTIN_ID, domain="health",
            doctrine_name="Functional Performance + Macro Nutrition",
            doctrine_summary="HIIT and compound lifts 3-4x per week. Hit daily protein target (200g) above all else. Lose weight through a modest caloric deficit, not crash dieting. Prioritize sleep and recovery. Minimum viable actions on hard days beat zero.",
            is_active=True,
        ),
        DoctrineProfile(
            user_id=DUSTIN_ID, domain="business",
            doctrine_name="Hormozi-style Value Creation",
            doctrine_summary="Compete on value, not price. Build an irresistible offer. Track your KPIs weekly. Acquire customers profitably. Reinvest margin into systems and team before lifestyle.",
            is_active=True,
        ),
    ]
    db.add_all(doctrines)
    db.flush()

    # ── 14. Agents catalog ────────────────────────────────────────────────────
    from app.models.agents import Agent
    agents_data = [
        dict(agent_key="orchestrator", display_name="JARVIS Orchestrator (CEO)", domain="system"),
        dict(agent_key="finance_cfo", display_name="Finance & CFO Agent", domain="finance"),
        dict(agent_key="tax_strategist", display_name="Tax Strategist Agent", domain="finance"),
        dict(agent_key="business_growth", display_name="Business Growth & Strategy Agent", domain="business"),
        dict(agent_key="operations", display_name="Operations Agent", domain="business"),
        dict(agent_key="health_coach", display_name="Health Coach Agent", domain="health"),
        dict(agent_key="consistency_engine", display_name="Consistency Engine", domain="health"),
        dict(agent_key="research_intelligence", display_name="Research & Intelligence Agent", domain="research"),
        dict(agent_key="real_estate_ceo", display_name="Real Estate Creative Finance CEO Agent", domain="real_estate"),
        dict(agent_key="task_planner", display_name="Task Planner Agent", domain="planning"),
    ]
    for a in agents_data:
        db.add(Agent(**a))
    db.flush()

    # ── 15. Automation policies — Dustin defaults ────────────────────────────
    policies = [
        ("task.auto_create", AutomationMode.auto),
        ("desktop.open_apps", AutomationMode.prompt),
        ("desktop.switch_window", AutomationMode.auto),
        ("desktop.search_files", AutomationMode.prompt),
        ("finance.create_snapshot", AutomationMode.auto),
        ("lead.update_stage", AutomationMode.prompt),
        ("briefing.generate", AutomationMode.auto),
    ]
    for key, mode in policies:
        db.add(AutomationPolicy(user_id=DUSTIN_ID, policy_key=key, default_mode=mode))
    db.flush()

    db.commit()
    print(f"✓ Household: {household.name}")
    print(f"✓ Users: Dustin ({DUSTIN_ID}), Abi ({ABI_ID})")
    print(f"✓ Businesses: {solar.name}, {ebay.name}, {etsy.name}")
    print(f"✓ Dustin debts: ${sum(d.current_balance for d in debts):,.0f} total")
    print(f"✓ Agents: {len(agents_data)} seeded")
    print("✓ Doctrine profiles, habits, sources, automation policies — all seeded.")
    print("\nSeed complete. Run `alembic upgrade head` first if you haven't.")


if __name__ == "__main__":
    engine = create_engine(settings.DATABASE_URL, echo=False)
    with Session(engine) as session:
        seed(session)
