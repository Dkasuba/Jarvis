"""Agent runtime models: Agent, AgentRun, AutomationPolicy, AutomationAction."""

import uuid
from datetime import datetime
from typing import Optional
from sqlalchemy import (
    String, Boolean, Text, DateTime,
    ForeignKey, func, UniqueConstraint, Index
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.enums import (
    AgentRunType, AgentRunStatus,
    AutomationMode, RiskLevel, ApprovalStatus
)


class Agent(Base):
    """Catalog of available specialist agents."""

    __tablename__ = "agents"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    agent_key: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    display_name: Mapped[str] = mapped_column(String(120), nullable=False)
    domain: Mapped[str] = mapped_column(String(32), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    runs: Mapped[list["AgentRun"]] = relationship("AgentRun", back_populates="agent")

    __table_args__ = (
        Index("ix_agents_domain", "domain"),
        Index("ix_agents_is_active", "is_active"),
    )


class AgentRun(Base):
    """Records every significant agent invocation."""

    __tablename__ = "agent_runs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    agent_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("agents.id"), nullable=False)
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    session_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("user_sessions.id"), nullable=True)
    run_type: Mapped[AgentRunType] = mapped_column(String(32), nullable=False, default=AgentRunType.interactive)
    status: Mapped[AgentRunStatus] = mapped_column(String(16), nullable=False, default=AgentRunStatus.pending)
    input_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    output_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    agent: Mapped["Agent"] = relationship("Agent", back_populates="runs")
    session: Mapped[Optional["UserSession"]] = relationship("UserSession", back_populates="agent_runs")  # noqa: F821
    actions: Mapped[list["AutomationAction"]] = relationship("AutomationAction", back_populates="agent_run")

    __table_args__ = (
        Index("ix_agent_runs_agent_id", "agent_id"),
        Index("ix_agent_runs_user_id", "user_id"),
        Index("ix_agent_runs_status", "status"),
        Index("ix_agent_runs_created_at", "created_at"),
    )


class AutomationPolicy(Base):
    """User-level automation defaults. One policy key per user (unique constraint)."""

    __tablename__ = "automation_policies"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    policy_key: Mapped[str] = mapped_column(String(64), nullable=False)
    default_mode: Mapped[AutomationMode] = mapped_column(String(16), nullable=False, default=AutomationMode.prompt)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        UniqueConstraint("user_id", "policy_key", name="uq_automation_policy_user_key"),
        Index("ix_automation_policies_user_id", "user_id"),
    )


class AutomationAction(Base):
    """Audit trail for every tool/automation action taken by agents."""

    __tablename__ = "automation_actions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    agent_run_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("agent_runs.id"), nullable=True)
    action_type: Mapped[str] = mapped_column(String(64), nullable=False)
    risk_level: Mapped[RiskLevel] = mapped_column(String(16), nullable=False, default=RiskLevel.safe)
    approval_status: Mapped[ApprovalStatus] = mapped_column(String(16), nullable=False, default=ApprovalStatus.pending)
    input_payload: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    result_payload: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    executed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    agent_run: Mapped[Optional["AgentRun"]] = relationship("AgentRun", back_populates="actions")

    __table_args__ = (
        Index("ix_automation_actions_user_id", "user_id"),
        Index("ix_automation_actions_agent_run_id", "agent_run_id"),
        Index("ix_automation_actions_approval_status", "approval_status"),
        Index("ix_automation_actions_risk_level", "risk_level"),
    )
