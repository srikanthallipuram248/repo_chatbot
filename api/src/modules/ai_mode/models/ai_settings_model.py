from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from src.core.database import Base


class AISettings(Base):
    __tablename__ = "ai_settings"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )

    enabled: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    provider: Mapped[str] = mapped_column(
        String(50),
        default="groq",
        nullable=False,
    )

    model: Mapped[str] = mapped_column(
        String(100),
        default="llama-3.3-70b-versatile",
        nullable=False,
    )

    temperature: Mapped[float] = mapped_column(
        Float,
        default=0.2,
        nullable=False,
    )

    max_tokens: Mapped[int] = mapped_column(
        Integer,
        default=2048,
        nullable=False,
    )

    daily_token_limit: Mapped[int] = mapped_column(
        Integer,
        default=500000,
        nullable=False,
    )

    monthly_token_limit: Mapped[int] = mapped_column(
        Integer,
        default=10000000,
        nullable=False,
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

    user = relationship(
        "User",
        back_populates="ai_settings",
    )