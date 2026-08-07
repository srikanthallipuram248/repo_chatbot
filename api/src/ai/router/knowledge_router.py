from __future__ import annotations

from typing import Any

from src.core.logging import get_logger

logger = get_logger(__name__)

from src.modules.chat.constants.chat_intents import ChatIntent
from src.modules.chat.constants.knowledge_sources import KnowledgeSource
from src.modules.chat.schemas.intent_result import IntentResult


class KnowledgeRouter:
    """
    Enterprise Knowledge Router.

    Responsibilities
    ----------------
    Decide where knowledge should come from.

    This class does NOT perform retrieval.

    It delegates to existing services.

    Supported sources
    -----------------
    • Documents
    • Repository
    • Database
    • Google Drive
    • OCR / Images
    • Web Search
    • Conversation Memory
    """

    def __init__(
        self,
        *,
        retrieval_service=None,
        repository_service=None,
        database_service=None,
        google_drive_service=None,
        ocr_service=None,
        web_search_service=None,
        memory_service=None,
        workspace_service=None,
    ):

        self.retrieval_service = retrieval_service
        self.repository_service = repository_service
        self.database_service = database_service
        self.google_drive_service = google_drive_service
        self.ocr_service = ocr_service
        self.web_search_service = web_search_service
        self.memory_service = memory_service
        self.workspace_service = workspace_service

    # ==========================================================
    # Public
    # ==========================================================

    def route(
        self,
        *,
        question: str,
        intent: IntentResult,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """
        Returns a context dictionary.

        The AIEngine consumes this dictionary
        when building the final prompt.
        """

        context = {
            "workspace": None,
            "documents": None,
            "repository": None,
            "database": None,
            "google_drive": None,
            "ocr": None,
            "web": None,
            "memory": None,
            "metadata": {
                "intent": intent.intent.value,
                "sources": [
                    source.value
                    for source in intent.sources
                ],
            },
        }

        workspace_keywords = (
            "workspace",
            "upload",
            "uploaded",
            "document",
            "documents",
            "file",
            "files",
            "repository",
            "repositories",
            "repo",
            "google drive",
            "conversation",
            "history",
            "count",
            "total",
            "recent",
            "latest",
            "list",
        )

        question_lower = question.lower()

        if any(
            keyword in question_lower
            for keyword in workspace_keywords
        ):

            if self.workspace_service:

                context["workspace"] = self._workspace(
                    question,
                    **kwargs,
                )

                return context

        sources = intent.sources

        if not sources:

            if intent.intent == ChatIntent.CONVERSATION:
                context["memory"] = self._memory(
                    question,
                    **kwargs,
                )

            return context

        for source in sources:

            if source == KnowledgeSource.FILE:
                context["documents"] = self._documents(
                    question,
                    **kwargs,
                )

            elif source == KnowledgeSource.REPOSITORY:
                context["repository"] = self._repository(
                    question,
                    **kwargs,
                )

            elif source == KnowledgeSource.DATABASE:
                context["database"] = self._database(
                    question,
                    **kwargs,
                )

            elif source == KnowledgeSource.APPLICATION:
                context["google_drive"] = self._google_drive(
                    question,
                    **kwargs,
                )

            elif source == KnowledgeSource.MEDIA:
                context["ocr"] = self._ocr(
                    question,
                    **kwargs,
                )

            elif source == KnowledgeSource.WEB:
                context["web"] = self._web(
                    question,
                    **kwargs,
                )

            elif source == KnowledgeSource.MEMORY:
                context["memory"] = self._memory(
                    question,
                    **kwargs,
                )

        return context

    # ==========================================================
    # Documents
    # ==========================================================

    def _documents(
        self,
        question: str,
        **kwargs,
    ):

        if self.retrieval_service is None:
            return None

        try:
            return self.retrieval_service.retrieve(
                question=question,
                **kwargs,
            )
        except Exception:
            logger.exception(
                "Document retrieval failed."
            )
            return None


    # Workspace helper
    def _workspace(
        self,
        question: str,
        **kwargs,
    ):

        if self.workspace_service is None:
            return None

        return self.workspace_service.execute(
            question=question,
            user_id=kwargs.get("user_id"),
        )

    # ==========================================================
    # Repository
    # ==========================================================

    def _repository(
        self,
        question: str,
        **kwargs,
    ):

        if self.repository_service is None:
            return None

        return self.repository_service.search(
            question=question,
            **kwargs,
        )

    # ==========================================================
    # Database
    # ==========================================================

    def _database(
        self,
        question: str,
        **kwargs,
    ):

        if self.database_service is None:
            return None

        return self.database_service.query(
            question=question,
            **kwargs,
        )

    # ==========================================================
    # Google Drive
    # ==========================================================

    def _google_drive(
        self,
        question: str,
        **kwargs,
    ):

        if self.google_drive_service is None:
            return None

        return self.google_drive_service.search(
            question=question,
            **kwargs,
        )

    # ==========================================================
    # OCR
    # ==========================================================

    def _ocr(
        self,
        question: str,
        **kwargs,
    ):

        if self.ocr_service is None:
            return None

        return self.ocr_service.search(
            question=question,
            **kwargs,
        )

    # ==========================================================
    # Web
    # ==========================================================

    def _web(
        self,
        question: str,
        **kwargs,
    ):

        if self.web_search_service is None:
            return None

        return self.web_search_service.search(
            question=question,
            **kwargs,
        )

    # ==========================================================
    # Memory
    # ==========================================================

    def _memory(
        self,
        question: str,
        **kwargs,
    ):

        if self.memory_service is None:
            return None

        return self.memory_service.search(
            question=question,
            **kwargs,
        )