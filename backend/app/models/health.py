"""Health models: HealthProfile, HealthLog, Habit, HabitLog."""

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
from app.enums import HabitDomain, HabitFrequency, CompletionType


class HealthProfile(Base):
    """One-to-one with User. Stores coaching config and defaults."""

    __tablename__ = "health_profiles"

    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    training_frequency_per_week: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    training_style: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    eating_style: Mapped[Optional[str]] = mapped_column(String(160), nullable=True)
    calorie_target: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    protein_target_grams: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    sleep_target_hours: Mapped[Optional[float]] = mapped_column(Numeric(4, 2), nullable=True)
    injuries_limitations: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    user: Mapped["User"] = relationship("User")  # noqa: F821


class HealthLog(Base):
    """Daily health entry. One per user per date recommended (not hard-enforced for flexibility)."""

    __tablename__ = "health_logs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    log_date: Mapped[date] = mapped_column(Date, nullable=False)
    weight_lbs: Mapped[Optional[float]] = mapped_column(Numeric(6, 2), nullable=True)
    workout_type: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)
    workout_minutes: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    calories: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    protein_grams: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    sleep_hours: Mapped[Optional[float]] = mapped_column(Numeric(4, 2), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user: Mapped["User"] = relationship("User")  # noqa: F821

    __table_args__ = (
        UniqueConstraint("user_id", "log_date", name="uq_health_log_user_date"),
        Index("ix_health_logs_user_id", "user_id"),
        Index("ix_health_logs_log_date", "log_date"),
    )


class Habit(Base):
    __tablename__ = "habits"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    domain: Mapped[HabitDomain] = mapped_column(String(32), nullable=False)
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    trigger_text: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    minimum_action: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    target_frequency: Mapped[HabitFrequency] = mapped_column(String(32), nullable=False, default=HabitFrequency.daily)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    user: Mapped["User"] = relationship("User")  # noqa: F821
    logs: Mapped[List["HabitLog"]] = relationship("HabitLog", back_populates="habit")

    __table_args__ = (
        Index("ix_habits_user_id", "user_id"),
        Index("ix_habits_is_active", "is_active"),
    )


class HabitLog(Base):
    __tablename__ = "habit_logs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    habit_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("habits.id", ondelete="CASCADE"), nullable=False)
    completed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    completion_type: Mapped[CompletionType] = mapped_column(String(32), nullable=False, default=CompletionType.full)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationships
    habit: Mapped["Habit"] = relationship("Habit", back_populates="logs")

    __table_args__ = (
        Index("ix_habit_logs_habit_id", "habit_id"),
        Index("ix_habit_logs_completed_at", "completed_at"),
    )
