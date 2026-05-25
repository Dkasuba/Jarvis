"""Knowledge and memory models: Document, DocumentChunk, Memory."""

import uuid
from datetime import datetime
from typing import Optional
from sqlalchemy import (
    String, Boolean, Text, DateTime, Integer, Numeric,
    ForeignKey, func, Index
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.enums import DocType, MemoryType, VisibilityScope


# pgvector support — imported conditionally so the app doesn't crash
# if pgvector isn't installed yet during development.
try:
    from pgvector.sqlalchemy import Vector
    _EMBEDDING_COL = Vector(1536)
except ImportError:
    # Fallback to Text until pgvector is confirmed installed.
    _EMBEDDING_COL = Text


class Document(Base):
    __tablename__ = "documents"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    owner_user_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    business_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("businesses.id"), nullable=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    doc_type: Mapped[DocType] = mapped_column(String(32), nullable=False, default=DocType.note)
    raw_text: Mapped[str] = mapped_column(Text, nullable=False)
    source_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    visibility_scope: Mapped[VisibilityScope] = mapped_column(String(32), nullable=False, default=VisibilityScope.private)
    # Soft-delete
    is_deleted: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    chunks: Mapped[list["DocumentChunk"]] = relationship("DocumentChunk", back_populates="document")

    __table_args__ = (
        Index("ix_documents_owner_user_id", "owner_user_id"),
        Index("ix_documents_doc_type", "doc_type"),
        Index("ix_documents_is_deleted", "is_deleted"),
    )


class DocumentChunk(Base):
    __tablename__ = "document_chunks"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    document_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("documents.id", ondelete="CASCADE"), nullable=False)
    chunk_index: Mapped[int] = mapped_column(Integer, nullable=False)
    chunk_text: Mapped[str] = mapped_column(Text, nullable=False)
    # pgvector Vector(1536) when available; falls back to Text in dev without pgvector
    embedding = mapped_column(_EMBEDDING_COL, nullable=True)
    metadata_: Mapped[Optional[dict]] = mapped_column("metadata", JSONB, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    document: Mapped["Document"] = relationship("Document", back_populates="chunks")

    __table_args__ = (
        Index("ix_document_chunks_document_id", "document_id"),
    )


class Memory(Base):
    """Long-term memory items for users or household context, with optional vector embeddings."""

    __tablename__ = "memories"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    owner_user_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    household_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("households.id"), nullable=True)
    memory_type: Mapped[MemoryType] = mapped_column(String(32), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    # 0.0 – 1.0 normalized confidence
    confidence_score: Mapped[float] = mapped_column(Numeric(4, 3), nullable=False, default=0.8)
    embedding = mapped_column(_EMBEDDING_COL, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    __table_args__ = (
        Index("ix_memories_owner_user_id", "owner_user_id"),
        Index("ix_memories_memory_type", "memory_type"),
    )
