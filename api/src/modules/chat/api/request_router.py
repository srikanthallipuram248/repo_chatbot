from __future__ import annotations

from typing import Optional

from sqlalchemy.orm import Session

from src.modules.chat.constants.chat_intents import (
    ChatIntent,
)
from src.modules.chat.services.intent_detector import (
    intent_detector,
)

from src.modules.databases.services.database_service import (
    database_service,
)


class RequestRouter:
    """
    Routes chat requests to the appropriate module.

    This class should NEVER contain business logic.

    It only decides WHICH module should handle
    the request.
    """

    def __init__(self, db: Session):

        self.db = db

    async def route(
        self,
        *,
        question: str,
        user_id: int,
        conversation_id: str,
        history,
        document_ids: Optional[list[int]] = None,
        repository_id: str | None = None,
        web_search: bool = False,
    ):

        intent = intent_detector.detect(question)

        print(
            f"Detected Intent : {intent.intent.value}"
        )

        # ==========================================
        # DATABASE
        # ==========================================

        if intent.intent == ChatIntent.DATABASE:

            return await self._database(
                question,
            )

        # ==========================================
        # REPOSITORY
        # ==========================================

        if intent.intent == ChatIntent.REPOSITORY:

            return await self._repository(
                question,
                repository_id,
            )

        # ==========================================
        # DOCUMENT
        # ==========================================

        if intent.intent == ChatIntent.DOCUMENT:

            return await self._document(
                question,
                document_ids,
            )

        # ==========================================
        # GOOGLE DRIVE
        # ==========================================

        if intent.intent == ChatIntent.GOOGLE_DRIVE:

            return await self._google_drive(
                question,
            )

        # ==========================================
        # WEB SEARCH
        # ==========================================

        if intent.intent == ChatIntent.WEB:

            return await self._web(
                question,
            )

        # ==========================================
        # GENERAL AI
        # ==========================================

        return await self._general_ai(
            question,
        )

    # =====================================================
    # Individual handlers
    # =====================================================

    async def _database(
        self,
        question: str,
    ):

        return database_service.query(
            connection_id="default",
            question=question,
        )

    async def _repository(
        self,
        question: str,
        repository_id: str | None,
    ):

        # TODO

        return None

    async def _document(
        self,
        question: str,
        document_ids,
    ):

        # TODO

        return None

    async def _google_drive(
        self,
        question: str,
    ):

        # TODO

        return None

    async def _web(
        self,
        question: str,
    ):

        # TODO

        return None

    async def _general_ai(
        self,
        question: str,
    ):

        # Continue existing AIEngine flow

        return None