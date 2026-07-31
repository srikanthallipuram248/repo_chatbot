"""
AI Usage Repository
"""

from datetime import datetime, timedelta

from sqlalchemy import func
from sqlalchemy.orm import Session

from src.modules.ai_mode.models.ai_usage_model import AIUsage


class AIUsageRepository:
    """
    Repository for AI usage tracking.
    """

    def create(
        self,
        db: Session,
        usage: AIUsage,
    ) -> AIUsage:
        """
        Create a new AI usage record.
        """
        db.add(usage)
        db.commit()
        db.refresh(usage)

        return usage

    def get_by_id(
        self,
        db: Session,
        usage_id: int,
    ) -> AIUsage | None:
        """
        Get usage by ID.
        """
        return (
            db.query(AIUsage)
            .filter(AIUsage.id == usage_id)
            .first()
        )

    def get_by_conversation(
        self,
        db: Session,
        conversation_id: str,
    ) -> list[AIUsage]:
        """
        Get all usage records for a conversation.
        """
        return (
            db.query(AIUsage)
            .filter(AIUsage.conversation_id == conversation_id)
            .order_by(AIUsage.created_at.asc())
            .all()
        )

    def get_user_usage(
        self,
        db: Session,
        user_id: int,
    ) -> list[AIUsage]:
        """
        Get all usage records for a user.
        """
        return (
            db.query(AIUsage)
            .filter(AIUsage.user_id == user_id)
            .order_by(AIUsage.created_at.desc())
            .all()
        )

    def get_today_usage(
        self,
        db: Session,
        user_id: int,
    ) -> list[AIUsage]:
        """
        Get today's AI usage.
        """
        today = datetime.utcnow().date()

        return (
            db.query(AIUsage)
            .filter(
                AIUsage.user_id == user_id,
                func.date(AIUsage.created_at) == today,
            )
            .all()
        )

    def get_month_usage(
        self,
        db: Session,
        user_id: int,
    ) -> list[AIUsage]:
        """
        Get current month's AI usage.
        """
        now = datetime.utcnow()

        return (
            db.query(AIUsage)
            .filter(
                AIUsage.user_id == user_id,
                func.extract("year", AIUsage.created_at) == now.year,
                func.extract("month", AIUsage.created_at) == now.month,
            )
            .all()
        )

    def get_daily_token_usage(
        self,
        db: Session,
        user_id: int,
    ) -> int:
        """
        Get total tokens used today.
        """
        today = datetime.utcnow().date()

        total = (
            db.query(func.coalesce(func.sum(AIUsage.total_tokens), 0))
            .filter(
                AIUsage.user_id == user_id,
                func.date(AIUsage.created_at) == today,
            )
            .scalar()
        )

        return int(total or 0)

    def get_monthly_token_usage(
        self,
        db: Session,
        user_id: int,
    ) -> int:
        """
        Get total tokens used this month.
        """
        now = datetime.utcnow()

        total = (
            db.query(func.coalesce(func.sum(AIUsage.total_tokens), 0))
            .filter(
                AIUsage.user_id == user_id,
                func.extract("year", AIUsage.created_at) == now.year,
                func.extract("month", AIUsage.created_at) == now.month,
            )
            .scalar()
        )

        return int(total or 0)

    def get_total_cost(
        self,
        db: Session,
        user_id: int,
    ) -> float:
        """
        Get total AI cost for a user.
        """
        total = (
            db.query(func.coalesce(func.sum(AIUsage.estimated_cost), 0))
            .filter(AIUsage.user_id == user_id)
            .scalar()
        )

        return float(total or 0)

    def delete(
        self,
        db: Session,
        usage: AIUsage,
    ) -> None:
        """
        Delete a usage record.
        """
        db.delete(usage)
        db.commit()