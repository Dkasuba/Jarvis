"""Identity and access models: Household, User, UserProfile, UserPermission, VoiceProfile, UserSession."""

import uuid
from datetime import datetime, time
from typing import Optional, List
from sqlalchemy import (
    String, Boolean, Text, DateTime, Time, Date, Integer,
    ForeignKey, func, UniqueConstraint, Index
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.enums import (
    UserRole, SessionType, ActiveContext,
    PermissionLevel, TtsProvider, HumorStyle
)


class Household(Base):
    __tablename__ = "households"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    timezone: Mapped[str] = mapped_column(String(64), nullable=False, default="America/New_York")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    users: Mapped[List["User"]] = relationship("User", back_populates="household", lazy="select")
    businesses: Mapped[List["Business"]] = relationship("Business", back_populates="household", lazy="select")  # noqa: F821


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    household_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("households.id", ondelete="CASCADE"), nullable=False)
    first_name: Mapped[str] = mapped_column(String(80), nullable=False)
    role: Mapped[UserRole] = mapped_column(String(32), nullable=False, default=UserRole.owner)
    email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, unique=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    preferred_wake_prompt: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    morning_window_start: Mapped[Optional[time]] = mapped_column(Time, nullable=True)
    morning_window_end: Mapped[Optional[time]] = mapped_column(Time, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    household: Mapped["Household"] = relationship("Household", back_populates="users")
    profile: Mapped[Optional["UserProfile"]] = relationship("UserProfile", back_populates="user", uselist=False)
    permissions: Mapped[List["UserPermission"]] = relationship("UserPermission", back_populates="user")
    voice_profile: Mapped[Optional["VoiceProfile"]] = relationship("VoiceProfile", back_populates="user", uselist=False)
    sessions: Mapped[List["UserSession"]] = relationship("UserSession", back_populates="user")

    __table_args__ = (
        Index("ix_users_household_id", "household_id"),
        Index("ix_users_is_active", "is_active"),
    )


class UserProfile(Base):
    __tablename__ = "user_profiles"

    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    date_of_birth: Mapped[Optional[datetime]] = mapped_column(Date, nullable=True)
    height_inches: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    current_weight_lbs: Mapped[Optional[float]] = mapped_column(nullable=True)
    target_weight_lbs: Mapped[Optional[float]] = mapped_column(nullable=True)
    preferred_briefing_days: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True, default=lambda: [0, 1, 2, 3, 4, 5, 6])
    locale_state: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    locale_city: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="profile")


class UserPermission(Base):
    __tablename__ = "user_permissions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    permission_key: Mapped[str] = mapped_column(String(64), nullable=False)
    permission_level: Mapped[PermissionLevel] = mapped_column(String(32), nullable=False, default=PermissionLevel.allow)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="permissions")

    __table_args__ = (
        UniqueConstraint("user_id", "permission_key", name="uq_user_permission_key"),
        Index("ix_user_permissions_user_id", "user_id"),
    )


class VoiceProfile(Base):
    __tablename__ = "voice_profiles"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True)
    wake_phrase_primary: Mapped[str] = mapped_column(String(120), nullable=False, default="Jarvis")
    wake_phrase_secondary: Mapped[Optional[str]] = mapped_column(String(160), nullable=True)
    tts_provider: Mapped[TtsProvider] = mapped_column(String(64), nullable=False, default=TtsProvider.elevenlabs)
    tts_voice_id: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    humor_style: Mapped[HumorStyle] = mapped_column(String(32), nullable=False, default=HumorStyle.dry)
    accent_style: Mapped[str] = mapped_column(String(64), nullable=False, default="british_sophisticated")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="voice_profile")


class UserSession(Base):
    __tablename__ = "user_sessions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    session_type: Mapped[SessionType] = mapped_column(String(32), nullable=False, default=SessionType.browser)
    active_context: Mapped[ActiveContext] = mapped_column(String(32), nullable=False, default=ActiveContext.self_)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    ended_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="sessions")
    agent_runs: Mapped[List["AgentRun"]] = relationship("AgentRun", back_populates="session")  # noqa: F821

    __table_args__ = (
        Index("ix_user_sessions_user_id", "user_id"),
        Index("ix_user_sessions_started_at", "started_at"),
    )
