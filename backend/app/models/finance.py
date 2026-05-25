"""Finance models: FinancialAccount, Debt, Asset, Goal, FinanceSnapshot."""

import uuid
from datetime import datetime, date
from typing import Optional
from sqlalchemy import (
    String, Boolean, Text, DateTime, Date, Numeric, Char,
    ForeignKey, func, UniqueConstraint, Index
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.enums import (
    AccountType, AccountSourceType,
    DebtType, DebtStatus,
    AssetType,
    GoalDomain, GoalStatus,
    VisibilityScope
)


class FinancialAccount(Base):
    __tablename__ = "financial_accounts"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    owner_user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    business_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("businesses.id"), nullable=True)
    account_name: Mapped[str] = mapped_column(String(120), nullable=False)
    account_type: Mapped[AccountType] = mapped_column(String(32), nullable=False)
    institution_name: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    last_known_balance: Mapped[Optional[float]] = mapped_column(Numeric(14, 2), nullable=True)
    currency_code: Mapped[str] = mapped_column(String(3), nullable=False, default="USD")
    source_type: Mapped[AccountSourceType] = mapped_column(String(32), nullable=False, default=AccountSourceType.manual)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    owner: Mapped["User"] = relationship("User", foreign_keys=[owner_user_id])  # noqa: F821

    __table_args__ = (
        Index("ix_financial_accounts_owner_user_id", "owner_user_id"),
        Index("ix_financial_accounts_is_active", "is_active"),
    )


class Debt(Base):
    __tablename__ = "debts"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    owner_user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    debt_name: Mapped[str] = mapped_column(String(120), nullable=False)
    debt_type: Mapped[DebtType] = mapped_column(String(32), nullable=False)
    secured_flag: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    current_balance: Mapped[float] = mapped_column(Numeric(14, 2), nullable=False)
    minimum_payment: Mapped[Optional[float]] = mapped_column(Numeric(14, 2), nullable=True)
    interest_rate_apr: Mapped[Optional[float]] = mapped_column(Numeric(6, 3), nullable=True)
    status: Mapped[DebtStatus] = mapped_column(String(16), nullable=False, default=DebtStatus.open)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    owner: Mapped["User"] = relationship("User", foreign_keys=[owner_user_id])  # noqa: F821

    __table_args__ = (
        Index("ix_debts_owner_user_id", "owner_user_id"),
        Index("ix_debts_status", "status"),
    )


class Asset(Base):
    __tablename__ = "assets"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    owner_user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    asset_name: Mapped[str] = mapped_column(String(120), nullable=False)
    asset_type: Mapped[AssetType] = mapped_column(String(32), nullable=False)
    estimated_value: Mapped[float] = mapped_column(Numeric(14, 2), nullable=False)
    source_type: Mapped[AccountSourceType] = mapped_column(String(32), nullable=False, default=AccountSourceType.manual)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    owner: Mapped["User"] = relationship("User", foreign_keys=[owner_user_id])  # noqa: F821

    __table_args__ = (
        Index("ix_assets_owner_user_id", "owner_user_id"),
        Index("ix_assets_asset_type", "asset_type"),
    )


class Goal(Base):
    __tablename__ = "goals"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    owner_user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    business_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("businesses.id"), nullable=True)
    domain: Mapped[GoalDomain] = mapped_column(String(32), nullable=False)
    goal_key: Mapped[str] = mapped_column(String(64), nullable=False)
    target_value: Mapped[Optional[float]] = mapped_column(Numeric(14, 2), nullable=True)
    target_unit: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    target_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    current_value: Mapped[Optional[float]] = mapped_column(Numeric(14, 2), nullable=True)
    status: Mapped[GoalStatus] = mapped_column(String(16), nullable=False, default=GoalStatus.active)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    owner: Mapped["User"] = relationship("User", foreign_keys=[owner_user_id])  # noqa: F821

    __table_args__ = (
        Index("ix_goals_owner_user_id", "owner_user_id"),
        Index("ix_goals_domain", "domain"),
        Index("ix_goals_status", "status"),
    )


class FinanceSnapshot(Base):
    """Daily net-worth snapshot. One per user per date (enforced by unique constraint)."""

    __tablename__ = "finance_snapshots"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    owner_user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    snapshot_date: Mapped[date] = mapped_column(Date, nullable=False)
    net_worth: Mapped[Optional[float]] = mapped_column(Numeric(14, 2), nullable=True)
    total_debt: Mapped[Optional[float]] = mapped_column(Numeric(14, 2), nullable=True)
    total_assets: Mapped[Optional[float]] = mapped_column(Numeric(14, 2), nullable=True)
    cash_on_hand: Mapped[Optional[float]] = mapped_column(Numeric(14, 2), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    owner: Mapped["User"] = relationship("User", foreign_keys=[owner_user_id])  # noqa: F821

    __table_args__ = (
        UniqueConstraint("owner_user_id", "snapshot_date", name="uq_finance_snapshot_user_date"),
        Index("ix_finance_snapshots_owner_user_id", "owner_user_id"),
        Index("ix_finance_snapshots_snapshot_date", "snapshot_date"),
    )
