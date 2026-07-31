"""
Document Chunk Model

Stores the source chunks before they are embedded
and indexed into the vector database.
"""

from __future__ import annotations

from sqlalchemy import (
    ForeignKey,
    Integer,
    Text,
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship,
)

from src.core.database import Base


class DocumentChunk(Base):
    __tablename__ = "document_chunks"

    # =====================================================
    # Primary Key
    # =====================================================

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    # =====================================================
    # Parent Document
    # =====================================================

    document_id: Mapped[int] = mapped_column(
        ForeignKey(
            "documents.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    # =====================================================
    # Chunk Information
    # =====================================================

    chunk_index: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    page_number: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    token_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    # =====================================================
    # Content
    # =====================================================

    text: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    # =====================================================
    # Relationships
    # =====================================================

    document = relationship(
        "Document",
        back_populates="chunks",
    )