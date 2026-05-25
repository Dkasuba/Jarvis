"""Initial migration — all JARVIS v1 tables.

Revision ID: 001
Revises:
Create Date: 2026-05-24
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # ── households ──────────────────────────────────────────────────────────
    op.create_table(
        "households",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("timezone", sa.String(64), nullable=False, server_default="America/New_York"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    # ── users ────────────────────────────────────────────────────────────────
    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("household_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("households.id", ondelete="CASCADE"), nullable=False),
        sa.Column("first_name", sa.String(80), nullable=False),
        sa.Column("role", sa.String(32), nullable=False, server_default="owner"),
        sa.Column("email", sa.String(255), nullable=True, unique=True),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default=sa.text("true")),
        sa.Column("preferred_wake_prompt", sa.String(120), nullable=True),
        sa.Column("morning_window_start", sa.Time, nullable=True),
        sa.Column("morning_window_end", sa.Time, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_users_household_id", "users", ["household_id"])
    op.create_index("ix_users_is_active", "users", ["is_active"])

    # ── user_profiles ────────────────────────────────────────────────────────
    op.create_table(
        "user_profiles",
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("date_of_birth", sa.Date, nullable=True),
        sa.Column("height_inches", sa.Integer, nullable=True),
        sa.Column("current_weight_lbs", sa.Numeric(6, 2), nullable=True),
        sa.Column("target_weight_lbs", sa.Numeric(6, 2), nullable=True),
        sa.Column("preferred_briefing_days", postgresql.JSONB, nullable=True),
        sa.Column("locale_state", sa.String(32), nullable=True),
        sa.Column("locale_city", sa.String(64), nullable=True),
        sa.Column("notes", sa.Text, nullable=True),
    )

    # ── user_permissions ─────────────────────────────────────────────────────
    op.create_table(
        "user_permissions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("permission_key", sa.String(64), nullable=False),
        sa.Column("permission_level", sa.String(32), nullable=False, server_default="allow"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.UniqueConstraint("user_id", "permission_key", name="uq_user_permission_key"),
    )
    op.create_index("ix_user_permissions_user_id", "user_permissions", ["user_id"])

    # ── voice_profiles ───────────────────────────────────────────────────────
    op.create_table(
        "voice_profiles",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True),
        sa.Column("wake_phrase_primary", sa.String(120), nullable=False, server_default="Jarvis"),
        sa.Column("wake_phrase_secondary", sa.String(160), nullable=True),
        sa.Column("tts_provider", sa.String(64), nullable=False, server_default="elevenlabs"),
        sa.Column("tts_voice_id", sa.String(128), nullable=True),
        sa.Column("humor_style", sa.String(32), nullable=False, server_default="dry"),
        sa.Column("accent_style", sa.String(64), nullable=False, server_default="british_sophisticated"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    # ── user_sessions ────────────────────────────────────────────────────────
    op.create_table(
        "user_sessions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("session_type", sa.String(32), nullable=False, server_default="browser"),
        sa.Column("active_context", sa.String(32), nullable=False, server_default="self"),
        sa.Column("started_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("ended_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_user_sessions_user_id", "user_sessions", ["user_id"])
    op.create_index("ix_user_sessions_started_at", "user_sessions", ["started_at"])

    # ── businesses ───────────────────────────────────────────────────────────
    op.create_table(
        "businesses",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("household_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("households.id", ondelete="CASCADE"), nullable=False),
        sa.Column("owner_user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("business_type", sa.String(64), nullable=False),
        sa.Column("status", sa.String(32), nullable=False, server_default="active"),
        sa.Column("description", sa.Text, nullable=True),
        sa.Column("visibility_scope", sa.String(32), nullable=False, server_default="private"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_businesses_household_id", "businesses", ["household_id"])
    op.create_index("ix_businesses_owner_user_id", "businesses", ["owner_user_id"])
    op.create_index("ix_businesses_status", "businesses", ["status"])

    # ── business_metrics ─────────────────────────────────────────────────────
    op.create_table(
        "business_metrics",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("business_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("businesses.id", ondelete="CASCADE"), nullable=False),
        sa.Column("metric_key", sa.String(64), nullable=False),
        sa.Column("metric_value", sa.Numeric(14, 2), nullable=False),
        sa.Column("metric_unit", sa.String(32), nullable=True),
        sa.Column("recorded_for_date", sa.Date, nullable=False),
        sa.Column("source_type", sa.String(32), nullable=False, server_default="manual"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_business_metrics_business_id", "business_metrics", ["business_id"])
    op.create_index("ix_business_metrics_recorded_for_date", "business_metrics", ["recorded_for_date"])

    # ── leads ────────────────────────────────────────────────────────────────
    op.create_table(
        "leads",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("business_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("businesses.id", ondelete="CASCADE"), nullable=False),
        sa.Column("owner_user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("created_by_user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("source", sa.String(64), nullable=False, server_default="manual"),
        sa.Column("lead_name", sa.String(160), nullable=True),
        sa.Column("phone", sa.String(40), nullable=True),
        sa.Column("email", sa.String(255), nullable=True),
        sa.Column("product_interest", sa.String(80), nullable=True),
        sa.Column("stage", sa.String(32), nullable=False, server_default="new"),
        sa.Column("estimated_value", sa.Numeric(14, 2), nullable=True),
        sa.Column("next_action_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("notes", sa.Text, nullable=True),
        sa.Column("is_deleted", sa.Boolean, nullable=False, server_default=sa.text("false")),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_leads_business_id", "leads", ["business_id"])
    op.create_index("ix_leads_owner_user_id", "leads", ["owner_user_id"])
    op.create_index("ix_leads_stage", "leads", ["stage"])
    op.create_index("ix_leads_next_action_at", "leads", ["next_action_at"])
    op.create_index("ix_leads_is_deleted", "leads", ["is_deleted"])

    # ── tasks ────────────────────────────────────────────────────────────────
    op.create_table(
        "tasks",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("owner_user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("business_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("businesses.id"), nullable=True),
        sa.Column("lead_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("leads.id"), nullable=True),
        sa.Column("created_by_user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("description", sa.Text, nullable=True),
        sa.Column("task_domain", sa.String(32), nullable=False, server_default="business"),
        sa.Column("priority", sa.String(16), nullable=False, server_default="medium"),
        sa.Column("status", sa.String(16), nullable=False, server_default="open"),
        sa.Column("due_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_by_type", sa.String(32), nullable=False, server_default="user"),
        sa.Column("is_deleted", sa.Boolean, nullable=False, server_default=sa.text("false")),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_tasks_owner_user_id", "tasks", ["owner_user_id"])
    op.create_index("ix_tasks_status", "tasks", ["status"])
    op.create_index("ix_tasks_due_at", "tasks", ["due_at"])
    op.create_index("ix_tasks_task_domain", "tasks", ["task_domain"])
    op.create_index("ix_tasks_is_deleted", "tasks", ["is_deleted"])

    # ── financial_accounts ───────────────────────────────────────────────────
    op.create_table(
        "financial_accounts",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("owner_user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("business_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("businesses.id"), nullable=True),
        sa.Column("account_name", sa.String(120), nullable=False),
        sa.Column("account_type", sa.String(32), nullable=False),
        sa.Column("institution_name", sa.String(120), nullable=True),
        sa.Column("last_known_balance", sa.Numeric(14, 2), nullable=True),
        sa.Column("currency_code", sa.String(3), nullable=False, server_default="USD"),
        sa.Column("source_type", sa.String(32), nullable=False, server_default="manual"),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default=sa.text("true")),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_financial_accounts_owner_user_id", "financial_accounts", ["owner_user_id"])

    # ── debts ────────────────────────────────────────────────────────────────
    op.create_table(
        "debts",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("owner_user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("debt_name", sa.String(120), nullable=False),
        sa.Column("debt_type", sa.String(32), nullable=False),
        sa.Column("secured_flag", sa.Boolean, nullable=False, server_default=sa.text("false")),
        sa.Column("current_balance", sa.Numeric(14, 2), nullable=False),
        sa.Column("minimum_payment", sa.Numeric(14, 2), nullable=True),
        sa.Column("interest_rate_apr", sa.Numeric(6, 3), nullable=True),
        sa.Column("status", sa.String(16), nullable=False, server_default="open"),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_debts_owner_user_id", "debts", ["owner_user_id"])
    op.create_index("ix_debts_status", "debts", ["status"])

    # ── assets ───────────────────────────────────────────────────────────────
    op.create_table(
        "assets",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("owner_user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("asset_name", sa.String(120), nullable=False),
        sa.Column("asset_type", sa.String(32), nullable=False),
        sa.Column("estimated_value", sa.Numeric(14, 2), nullable=False),
        sa.Column("source_type", sa.String(32), nullable=False, server_default="manual"),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_assets_owner_user_id", "assets", ["owner_user_id"])

    # ── goals ────────────────────────────────────────────────────────────────
    op.create_table(
        "goals",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("owner_user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("business_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("businesses.id"), nullable=True),
        sa.Column("domain", sa.String(32), nullable=False),
        sa.Column("goal_key", sa.String(64), nullable=False),
        sa.Column("target_value", sa.Numeric(14, 2), nullable=True),
        sa.Column("target_unit", sa.String(32), nullable=True),
        sa.Column("target_date", sa.Date, nullable=True),
        sa.Column("current_value", sa.Numeric(14, 2), nullable=True),
        sa.Column("status", sa.String(16), nullable=False, server_default="active"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_goals_owner_user_id", "goals", ["owner_user_id"])
    op.create_index("ix_goals_domain", "goals", ["domain"])
    op.create_index("ix_goals_status", "goals", ["status"])

    # ── finance_snapshots ────────────────────────────────────────────────────
    op.create_table(
        "finance_snapshots",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("owner_user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("snapshot_date", sa.Date, nullable=False),
        sa.Column("net_worth", sa.Numeric(14, 2), nullable=True),
        sa.Column("total_debt", sa.Numeric(14, 2), nullable=True),
        sa.Column("total_assets", sa.Numeric(14, 2), nullable=True),
        sa.Column("cash_on_hand", sa.Numeric(14, 2), nullable=True),
        sa.Column("notes", sa.Text, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.UniqueConstraint("owner_user_id", "snapshot_date", name="uq_finance_snapshot_user_date"),
    )
    op.create_index("ix_finance_snapshots_owner_user_id", "finance_snapshots", ["owner_user_id"])
    op.create_index("ix_finance_snapshots_snapshot_date", "finance_snapshots", ["snapshot_date"])

    # ── health_profiles ──────────────────────────────────────────────────────
    op.create_table(
        "health_profiles",
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("training_frequency_per_week", sa.Integer, nullable=True),
        sa.Column("training_style", sa.String(120), nullable=True),
        sa.Column("eating_style", sa.String(160), nullable=True),
        sa.Column("calorie_target", sa.Integer, nullable=True),
        sa.Column("protein_target_grams", sa.Integer, nullable=True),
        sa.Column("sleep_target_hours", sa.Numeric(4, 2), nullable=True),
        sa.Column("injuries_limitations", sa.Text, nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    # ── health_logs ──────────────────────────────────────────────────────────
    op.create_table(
        "health_logs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("log_date", sa.Date, nullable=False),
        sa.Column("weight_lbs", sa.Numeric(6, 2), nullable=True),
        sa.Column("workout_type", sa.String(80), nullable=True),
        sa.Column("workout_minutes", sa.Integer, nullable=True),
        sa.Column("calories", sa.Integer, nullable=True),
        sa.Column("protein_grams", sa.Integer, nullable=True),
        sa.Column("sleep_hours", sa.Numeric(4, 2), nullable=True),
        sa.Column("notes", sa.Text, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.UniqueConstraint("user_id", "log_date", name="uq_health_log_user_date"),
    )
    op.create_index("ix_health_logs_user_id", "health_logs", ["user_id"])
    op.create_index("ix_health_logs_log_date", "health_logs", ["log_date"])

    # ── habits ───────────────────────────────────────────────────────────────
    op.create_table(
        "habits",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("domain", sa.String(32), nullable=False),
        sa.Column("title", sa.String(160), nullable=False),
        sa.Column("trigger_text", sa.String(255), nullable=True),
        sa.Column("minimum_action", sa.String(255), nullable=True),
        sa.Column("target_frequency", sa.String(32), nullable=False, server_default="daily"),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_habits_user_id", "habits", ["user_id"])

    # ── habit_logs ───────────────────────────────────────────────────────────
    op.create_table(
        "habit_logs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("habit_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("habits.id", ondelete="CASCADE"), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("completion_type", sa.String(32), nullable=False, server_default="full"),
        sa.Column("notes", sa.Text, nullable=True),
    )
    op.create_index("ix_habit_logs_habit_id", "habit_logs", ["habit_id"])

    # ── sources ──────────────────────────────────────────────────────────────
    op.create_table(
        "sources",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("source_name", sa.String(160), nullable=False),
        sa.Column("source_url", sa.Text, nullable=False),
        sa.Column("source_type", sa.String(32), nullable=False),
        sa.Column("domain_category", sa.String(32), nullable=False),
        sa.Column("trust_score", sa.Numeric(4, 2), nullable=False, server_default="5.0"),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_sources_domain_category", "sources", ["domain_category"])

    # ── briefing_runs ────────────────────────────────────────────────────────
    op.create_table(
        "briefing_runs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("briefing_date", sa.Date, nullable=False),
        sa.Column("briefing_type", sa.String(32), nullable=False, server_default="morning_intelligence"),
        sa.Column("status", sa.String(16), nullable=False, server_default="pending"),
        sa.Column("summary_text", sa.Text, nullable=True),
        sa.Column("total_duration_seconds", sa.Integer, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.UniqueConstraint("user_id", "briefing_date", "briefing_type", name="uq_briefing_run_user_date_type"),
    )
    op.create_index("ix_briefing_runs_user_id", "briefing_runs", ["user_id"])
    op.create_index("ix_briefing_runs_briefing_date", "briefing_runs", ["briefing_date"])

    # ── briefing_items ───────────────────────────────────────────────────────
    op.create_table(
        "briefing_items",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("briefing_run_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("briefing_runs.id", ondelete="CASCADE"), nullable=False),
        sa.Column("category", sa.String(32), nullable=False),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("why_it_matters", sa.Text, nullable=False),
        sa.Column("action_signal", sa.String(255), nullable=True),
        sa.Column("urgency_score", sa.Numeric(4, 2), nullable=False, server_default="5.0"),
        sa.Column("source_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("sources.id"), nullable=True),
        sa.Column("source_url", sa.Text, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_briefing_items_briefing_run_id", "briefing_items", ["briefing_run_id"])

    # ── doctrine_profiles ────────────────────────────────────────────────────
    op.create_table(
        "doctrine_profiles",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("domain", sa.String(32), nullable=False),
        sa.Column("doctrine_name", sa.String(160), nullable=False),
        sa.Column("doctrine_summary", sa.Text, nullable=False),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_doctrine_profiles_domain", "doctrine_profiles", ["domain"])

    # ── research_runs ────────────────────────────────────────────────────────
    op.create_table(
        "research_runs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("agent_name", sa.String(64), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("focus_area", sa.String(64), nullable=False),
        sa.Column("run_type", sa.String(32), nullable=False, server_default="manual"),
        sa.Column("status", sa.String(16), nullable=False, server_default="pending"),
        sa.Column("result_summary", sa.Text, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    # ── documents ────────────────────────────────────────────────────────────
    op.create_table(
        "documents",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("owner_user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("business_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("businesses.id"), nullable=True),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("doc_type", sa.String(32), nullable=False, server_default="note"),
        sa.Column("raw_text", sa.Text, nullable=False),
        sa.Column("source_url", sa.Text, nullable=True),
        sa.Column("visibility_scope", sa.String(32), nullable=False, server_default="private"),
        sa.Column("is_deleted", sa.Boolean, nullable=False, server_default=sa.text("false")),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_documents_owner_user_id", "documents", ["owner_user_id"])

    # ── document_chunks ──────────────────────────────────────────────────────
    op.create_table(
        "document_chunks",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("document_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("documents.id", ondelete="CASCADE"), nullable=False),
        sa.Column("chunk_index", sa.Integer, nullable=False),
        sa.Column("chunk_text", sa.Text, nullable=False),
        sa.Column("embedding", sa.Text, nullable=True),  # Replaced with Vector(1536) once pgvector confirmed
        sa.Column("metadata", postgresql.JSONB, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_document_chunks_document_id", "document_chunks", ["document_id"])

    # ── memories ─────────────────────────────────────────────────────────────
    op.create_table(
        "memories",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("owner_user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("household_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("households.id"), nullable=True),
        sa.Column("memory_type", sa.String(32), nullable=False),
        sa.Column("content", sa.Text, nullable=False),
        sa.Column("confidence_score", sa.Numeric(4, 3), nullable=False, server_default="0.8"),
        sa.Column("embedding", sa.Text, nullable=True),  # Replace with Vector(1536)
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_memories_owner_user_id", "memories", ["owner_user_id"])

    # ── agents ───────────────────────────────────────────────────────────────
    op.create_table(
        "agents",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("agent_key", sa.String(64), nullable=False, unique=True),
        sa.Column("display_name", sa.String(120), nullable=False),
        sa.Column("domain", sa.String(32), nullable=False),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_agents_domain", "agents", ["domain"])

    # ── agent_runs ───────────────────────────────────────────────────────────
    op.create_table(
        "agent_runs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("agent_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("agents.id"), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("session_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("user_sessions.id"), nullable=True),
        sa.Column("run_type", sa.String(32), nullable=False, server_default="interactive"),
        sa.Column("status", sa.String(16), nullable=False, server_default="pending"),
        sa.Column("input_summary", sa.Text, nullable=True),
        sa.Column("output_summary", sa.Text, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_agent_runs_agent_id", "agent_runs", ["agent_id"])
    op.create_index("ix_agent_runs_user_id", "agent_runs", ["user_id"])
    op.create_index("ix_agent_runs_status", "agent_runs", ["status"])

    # ── automation_policies ──────────────────────────────────────────────────
    op.create_table(
        "automation_policies",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("policy_key", sa.String(64), nullable=False),
        sa.Column("default_mode", sa.String(16), nullable=False, server_default="prompt"),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.UniqueConstraint("user_id", "policy_key", name="uq_automation_policy_user_key"),
    )
    op.create_index("ix_automation_policies_user_id", "automation_policies", ["user_id"])

    # ── automation_actions ───────────────────────────────────────────────────
    op.create_table(
        "automation_actions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("agent_run_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("agent_runs.id"), nullable=True),
        sa.Column("action_type", sa.String(64), nullable=False),
        sa.Column("risk_level", sa.String(16), nullable=False, server_default="safe"),
        sa.Column("approval_status", sa.String(16), nullable=False, server_default="pending"),
        sa.Column("input_payload", postgresql.JSONB, nullable=True),
        sa.Column("result_payload", postgresql.JSONB, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("executed_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_automation_actions_user_id", "automation_actions", ["user_id"])
    op.create_index("ix_automation_actions_agent_run_id", "automation_actions", ["agent_run_id"])
    op.create_index("ix_automation_actions_approval_status", "automation_actions", ["approval_status"])


def downgrade() -> None:
    op.drop_table("automation_actions")
    op.drop_table("automation_policies")
    op.drop_table("agent_runs")
    op.drop_table("agents")
    op.drop_table("memories")
    op.drop_table("document_chunks")
    op.drop_table("documents")
    op.drop_table("research_runs")
    op.drop_table("doctrine_profiles")
    op.drop_table("briefing_items")
    op.drop_table("briefing_runs")
    op.drop_table("sources")
    op.drop_table("habit_logs")
    op.drop_table("habits")
    op.drop_table("health_logs")
    op.drop_table("health_profiles")
    op.drop_table("finance_snapshots")
    op.drop_table("goals")
    op.drop_table("assets")
    op.drop_table("debts")
    op.drop_table("financial_accounts")
    op.drop_table("tasks")
    op.drop_table("leads")
    op.drop_table("business_metrics")
    op.drop_table("businesses")
    op.drop_table("user_sessions")
    op.drop_table("voice_profiles")
    op.drop_table("user_permissions")
    op.drop_table("user_profiles")
    op.drop_table("users")
    op.drop_table("households")
