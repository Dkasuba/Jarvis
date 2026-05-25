"""Research and doctrine models: Source, BriefingRun, BriefingItem, DoctrineProfile, ResearchRun."""

import uuid
from datetime import datetime, date
from typing import Optional, List
from sqlalchemy import (
    String, Boolean, Text, DateTime, Date, Numeric, Integer,
    ForeignKey, func, UniqueConstraint, Index
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.enums import (
    SourceType, DomainCategory,
    BriefingType, BriefingStatus, BriefingCategory,
    DocDomain, ResearchRunType, ResearchStatus
)


class Source(Base):
    __tablename__ = "sources"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    source_name: Mapped[str] = mapped_column(String(160), nullable=False)
    source_url: Mapped[str] = mapped_column(Text, nullable=False)
    source_type: Mapped[SourceType] = mapped_column(String(32), nullable=False)
    domain_category: Mapped[DomainCategory] = mapped_column(String(32), nullable=False)
    trust_score: Mapped[float] = mapped_column(Numeric(4, 2), nullable=False, default=5.0)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    briefing_items: Mapped[List["BriefingItem"]] = relationship("BriefingItem", back_populates="source_ref")

    __table_args__ = (
        Index("ix_sources_domain_category", "domain_category"),
        Index("ix_sources_is_active", "is_active"),
    )


class BriefingRun(Base):
    """One morning briefing generation event. One per user per date (soft enforcement via index)."""

    __tablename__ = "briefing_runs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    briefing_date: Mapped[date] = mapped_column(Date, nullable=False)
    briefing_type: Mapped[BriefingType] = mapped_column(String(32), nullable=False, default=BriefingType.morning_intelligence)
    status: Mapped[BriefingStatus] = mapped_column(String(16), nullable=False, default=BriefingStatus.pending)
    summary_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    total_duration_seconds: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user: Mapped["User"] = relationship("User")  # noqa: F821
    items: Mapped[List["BriefingItem"]] = relationship("BriefingItem", back_populates="briefing_run")

    __table_args__ = (
        UniqueConstraint("user_id", "briefing_date", "briefing_type", name="uq_briefing_run_user_date_type"),
        Index("ix_briefing_runs_user_id", "user_id"),
        Index("ix_briefing_runs_briefing_date", "briefing_date"),
        Index("ix_briefing_runs_status", "status"),
    )


class BriefingItem(Base):
    __tablename__ = "briefing_items"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    briefing_run_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("briefing_runs.id", ondelete="CASCADE"), nullable=False)
    category: Mapped[BriefingCategory] = mapped_column(String(32), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    why_it_matters: Mapped[str] = mapped_column(Text, nullable=False)
    action_signal: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    urgency_score: Mapped[float] = mapped_column(Numeric(4, 2), nullable=False, default=5.0)
    source_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("sources.id"), nullable=True)
    source_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    briefing_run: Mapped["BriefingRun"] = relationship("BriefingRun", back_populates="items")
    source_ref: Mapped[Optional["Source"]] = relationship("Source", back_populates="briefing_items")

    __table_args__ = (
        Index("ix_briefing_items_briefing_run_id", "briefing_run_id"),
        Index("ix_briefing_items_category", "category"),
    )


class DoctrineProfile(Base):
    """Encodes strategic/philosophical guidance for each agent domain."""

    __tablename__ = "doctrine_profiles"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    domain: Mapped[str] = mapped_column(String(32), nullable=False)
    doctrine_name: Mapped[str] = mapped_column(String(160), nullable=False)
    doctrine_summary: Mapped[str] = mapped_column(Text, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        Index("ix_doctrine_profiles_domain", "domain"),
        Index("ix_doctrine_profiles_is_active", "is_active"),
    )


class ResearchRun(Base):
    __tablename__ = "research_runs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    agent_name: Mapped[str] = mapped_column(String(64), nullable=False)
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    focus_area: Mapped[str] = mapped_column(String(64), nullable=False)
    run_type: Mapped[ResearchRunType] = mapped_column(String(32), nullable=False, default=ResearchRunType.manual)
    status: Mapped[ResearchStatus] = mapped_column(String(16), nullable=False, default=ResearchStatus.pending)
    result_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        Index("ix_research_runs_focus_area", "focus_area"),
        Index("ix_research_runs_status", "status"),
    )
