"""
AI Execution Service
"""

import time
from sqlalchemy.orm import Session

from src.ai.langgraph.graph import ChatGraph
from src.modules.ai_mode.services.ai_settings_service import AISettingsService
from src.modules.ai_mode.repositories.ai_usage_repository import (
    AIUsageRepository,
)
from src.modules.ai_mode.models.ai_usage_model import AIUsage


class AIExecutionService:
    """
    Executes AI requests using the configured AI provider.
    """

    _graph = ChatGraph()

    def __init__(self, db: Session):
        self.db = db

        self.graph = self._graph

        self.settings_service = AISettingsService()
        self.usage_repository = AIUsageRepository()

    async def execute_chat(
        self,
        *,
        user_id: int,
        conversation_id: str,
        question: str,
        history: list,
        document_ids: list[int] | None = None,
    ) -> dict:

        # ----------------------------------------
        # Load AI Settings
        # ----------------------------------------

        settings = self.settings_service.get_or_create_settings(
            db=self.db,
            user_id=user_id,
        )

        if not settings.enabled:
            raise ValueError(
                "AI Mode is disabled."
            )

        # ----------------------------------------
        # Check Token Limits
        # ----------------------------------------

        remaining_daily = (
            self.settings_service.get_remaining_daily_tokens(
                self.db,
                user_id,
            )
        )

        if remaining_daily <= 0:
            raise ValueError(
                "Daily token limit exceeded."
            )

        remaining_monthly = (
            self.settings_service.get_remaining_monthly_tokens(
                self.db,
                user_id,
            )
        )

        if remaining_monthly <= 0:
            raise ValueError(
                "Monthly token limit exceeded."
            )

        # ----------------------------------------
        # Execute Graph
        # ----------------------------------------

        start = time.perf_counter()

        result = await self.graph.run(
            question=question,
            history=history,
            document_ids=document_ids,
        )

        elapsed_ms = int(
            (time.perf_counter() - start) * 1000
        )

        # ----------------------------------------
        # Save Usage
        # ----------------------------------------

        usage = result.get("usage", {})

        self.usage_repository.create(
            db=self.db,
            usage=AIUsage(
                user_id=user_id,
                conversation_id=conversation_id,
                provider=settings.provider,
                model=settings.model,
                prompt_tokens=usage.get(
                    "prompt_tokens",
                    0,
                ),
                completion_tokens=usage.get(
                    "completion_tokens",
                    0,
                ),
                total_tokens=usage.get(
                    "total_tokens",
                    0,
                ),
                estimated_cost=usage.get(
                    "estimated_cost",
                    0,
                ),
                response_time_ms=elapsed_ms,
            ),
        )

        return result