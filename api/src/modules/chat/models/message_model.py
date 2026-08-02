from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from uuid import uuid4

from sqlalchemy import (
    DateTime,
    Enum,
    ForeignKey,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship,
)

from src.core.database import Base
from src.modules.chat.enums.message_role import MessageRole

if TYPE_CHECKING:
    from src.modules.chat.models.conversation_model import Conversation


class Message(Base):
    """
    Conversation message.
    """

    __tablename__ = "messages"

    # ======================================================
    # Primary Key
    # ======================================================

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid4()),
    )

    # ======================================================
    # Foreign Key
    # ======================================================

    conversation_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey(
            "conversations.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    # ======================================================
    # Message
    # ======================================================

    role: Mapped[MessageRole] = mapped_column(
        Enum(MessageRole),
        nullable=False,
    )

    content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    sources: Mapped[dict | list | None] = mapped_column(
        JSON,
        nullable=True,
    )

    # ======================================================
    # Additional Metadata
    # Used for repository cards, dashboards,
    # document metadata, future message types, etc.
    # ======================================================

    message_metadata: Mapped[dict] = mapped_column(
        JSON,
        nullable=False,
        default=dict,
    )

    # ======================================================
    # Audit
    # ======================================================

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False,
        index=True,
    )

    # ======================================================
    # Relationships
    # ======================================================

    conversation: Mapped["Conversation"] = relationship(
        "Conversation",
        back_populates="messages",
    )

    def __repr__(self) -> str:
        return (
            f"Message("
            f"id={self.id!r}, "
            f"conversation_id={self.conversation_id!r}, "
            f"role={self.role.value!r}"
            f")"
        )