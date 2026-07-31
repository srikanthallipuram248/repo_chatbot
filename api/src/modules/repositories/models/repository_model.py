from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import DateTime, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.database import Base
from src.modules.repositories.enums.repository_status import (
    RepositoryStatus,
)
from src.modules.repositories.enums.repository_source import (
    RepositorySource,
)


class RepositoryModel(Base):
    """
    Repository metadata and lifecycle information.
    """

    __tablename__ = "repositories"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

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

    status: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default=RepositoryStatus.PENDING.value,
    )

    branch: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    local_path: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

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