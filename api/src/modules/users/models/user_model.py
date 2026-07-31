"""
User Database Model
"""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean
from sqlalchemy import DateTime
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import func
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column
from sqlalchemy.orm import relationship

from src.core.database import Base

if TYPE_CHECKING:
    from src.modules.chat.models.conversation_model import Conversation
    from src.modules.ai_mode.models.ai_settings_model import AISettings
    from src.modules.ai_mode.models.ai_usage_model import AIUsage
    from src.modules.integrations.google_drive.models.google_oauth_state_model import (
        GoogleOAuthState,
    )


class User(Base):
    """
    User table.
    """

    __tablename__ = "users"

    # ======================================================
    # Primary Key
    # ======================================================

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    # ======================================================
    # Basic Information
    # ======================================================

    first_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    last_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
        index=True,
    )

    password: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    # ======================================================
    # Status
    # ======================================================

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    is_superuser: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )

    # ======================================================
    # Audit
    # ======================================================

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

    # ======================================================
    # Chat Relationships
    # ======================================================

    conversations: Mapped[list["Conversation"]] = relationship(
        "Conversation",
        back_populates="user",
        cascade="all, delete-orphan",
    )

    # ======================================================
    # Google Drive Relationships
    # ======================================================

    google_oauth_states: Mapped[list["GoogleOAuthState"]] = relationship(
        "GoogleOAuthState",
        back_populates="user",
        cascade="all, delete-orphan",
    )

    # ======================================================
    # AI Mode Relationships
    # ======================================================

    ai_settings: Mapped["AISettings"] = relationship(
        "AISettings",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )

    ai_usage: Mapped[list["AIUsage"]] = relationship(
        "AIUsage",
        back_populates="user",
        cascade="all, delete-orphan",
    )

    # ======================================================
    # Helpers
    # ======================================================

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"