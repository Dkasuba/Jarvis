"""Business operations models: Business, BusinessMetric, Lead, Task."""

import uuid
from datetime import datetime, date
from typing import Optional, List
from sqlalchemy import (
    String, Boolean, Text, DateTime, Date, Numeric, Integer,
    ForeignKey, func, Index
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.enums import (
    BusinessType, BusinessStatus, MetricSourceType,
    LeadSource, LeadStage,
    TaskDomain, TaskPriority, TaskStatus, TaskCreatedBy,
    VisibilityScope
)


class Business(Base):
    __tablename__ = "businesses"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    household_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("households.id", ondelete="CASCADE"), nullable=False)
    owner_user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    business_type: Mapped[BusinessType] = mapped_column(String(64), nullable=False)
    status: Mapped[BusinessStatus] = mapped_column(String(32), nullable=False, default=BusinessStatus.active)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    visibility_scope: Mapped[VisibilityScope] = mapped_column(String(32), nullable=False, default=VisibilityScope.private)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    household: Mapped["Household"] = relationship("Household", back_populates="businesses")  # noqa: F821
    owner: Mapped["User"] = relationship("User")  # noqa: F821
    metrics: Mapped[List["BusinessMetric"]] = relationship("BusinessMetric", back_populates="business")
    leads: Mapped[List["Lead"]] = relationship("Lead", back_populates="business")
    tasks: Mapped[List["Task"]] = relationship("Task", back_populates="business")

    __table_args__ = (
        Index("ix_businesses_household_id", "household_id"),
        Index("ix_businesses_owner_user_id", "owner_user_id"),
        Index("ix_businesses_status", "status"),
    )


class BusinessMetric(Base):
    __tablename__ = "business_metrics"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    business_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("businesses.id", ondelete="CASCADE"), nullable=False)
    metric_key: Mapped[str] = mapped_column(String(64), nullable=False)
    metric_value: Mapped[float] = mapped_column(Numeric(14, 2), nullable=False)
    metric_unit: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    recorded_for_date: Mapped[date] = mapped_column(Date, nullable=False)
    source_type: Mapped[MetricSourceType] = mapped_column(String(32), nullable=False, default=MetricSourceType.manual)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    business: Mapped["Business"] = relationship("Business", back_populates="metrics")

    __table_args__ = (
        Index("ix_business_metrics_business_id", "business_id"),
        Index("ix_business_metrics_recorded_for_date", "recorded_for_date"),
    )


class Lead(Base):
    __tablename__ = "leads"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    business_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("businesses.id", ondelete="CASCADE"), nullable=False)
    owner_user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    created_by_user_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    source: Mapped[LeadSource] = mapped_column(String(64), nullable=False, default=LeadSource.manual)
    lead_name: Mapped[Optional[str]] = mapped_column(String(160), nullable=True)
    phone: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    product_interest: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)
    stage: Mapped[LeadStage] = mapped_column(String(32), nullable=False, default=LeadStage.new)
    estimated_value: Mapped[Optional[float]] = mapped_column(Numeric(14, 2), nullable=True)
    next_action_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    # Soft-delete support
    is_deleted: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    business: Mapped["Business"] = relationship("Business", back_populates="leads")
    owner: Mapped["User"] = relationship("User", foreign_keys=[owner_user_id])  # noqa: F821
    tasks: Mapped[List["Task"]] = relationship("Task", back_populates="lead")

    __table_args__ = (
        Index("ix_leads_business_id", "business_id"),
        Index("ix_leads_owner_user_id", "owner_user_id"),
        Index("ix_leads_stage", "stage"),
        Index("ix_leads_next_action_at", "next_action_at"),
        Index("ix_leads_is_deleted", "is_deleted"),
    )


class Task(Base):
    __tablename__ = "tasks"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    owner_user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    business_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("businesses.id"), nullable=True)
    lead_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("leads.id"), nullable=True)
    created_by_user_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    task_domain: Mapped[TaskDomain] = mapped_column(String(32), nullable=False, default=TaskDomain.business)
    priority: Mapped[TaskPriority] = mapped_column(String(16), nullable=False, default=TaskPriority.medium)
    status: Mapped[TaskStatus] = mapped_column(String(16), nullable=False, default=TaskStatus.open)
    due_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_by_type: Mapped[TaskCreatedBy] = mapped_column(String(32), nullable=False, default=TaskCreatedBy.user)
    # Soft-delete support
    is_deleted: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    owner: Mapped["User"] = relationship("User", foreign_keys=[owner_user_id])  # noqa: F821
    business: Mapped[Optional["Business"]] = relationship("Business", back_populates="tasks")
    lead: Mapped[Optional["Lead"]] = relationship("Lead", back_populates="tasks")

    __table_args__ = (
        Index("ix_tasks_owner_user_id", "owner_user_id"),
        Index("ix_tasks_status", "status"),
        Index("ix_tasks_due_at", "due_at"),
        Index("ix_tasks_task_domain", "task_domain"),
        Index("ix_tasks_is_deleted", "is_deleted"),
    )
