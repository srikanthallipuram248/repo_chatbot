from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import DateTime, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.database import Base
from src.modules.repositories.enums.repository_source import (
    RepositorySource,
)
from src.modules.repositories.enums.repository_status import (
    RepositoryStatus,
)


class RepositoryModel(Base):
    """
    Repository metadata and lifecycle information.

    Processing progress is stored separately from the lifecycle status.

    Example:

        status = "indexing"
        progress = 73
        current_step = "Generating embeddings and indexing (128/187)"
    """

    __tablename__ = "repositories"

    # ============================================================
    # Identity
    # ============================================================

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    # ============================================================
    # Repository Information
    # ============================================================

    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    source_url: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        unique=True,
        index=True,
    )

    source_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default=RepositorySource.GITHUB.value,
    )

    branch: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    local_path: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # ============================================================
    # Processing Status
    # ============================================================

    status: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default=RepositoryStatus.PENDING.value,
    )

    progress: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )

    current_step: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        default="Waiting to start",
    )

    # ============================================================
    # Timestamps
    # ============================================================

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    # ============================================================
    # Relationships
    # ============================================================

    files: Mapped[list["RepositoryFileModel"]] = relationship(
        "RepositoryFileModel",
        back_populates="repository",
        cascade="all, delete-orphan",
    )

    analysis: Mapped["RepositoryAnalysisModel | None"] = relationship(
        "RepositoryAnalysisModel",
        back_populates="repository",
        uselist=False,
        cascade="all, delete-orphan",
    )