from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any

from sqlalchemy.orm import Session

from src.modules.chat.constants.knowledge_sources import KnowledgeSource
from src.modules.chat.schemas.intent_result import IntentResult

from src.ai.tools.document_search_tool import DocumentSearchTool

from src.modules.databases.services.database_service import (
    database_service,
)
from src.modules.integrations.google_drive.services.google_drive_auth_service import (
    GoogleDriveAuthService,
)

from src.modules.integrations.google_drive.services.google_drive_service import (
    GoogleDriveService,
)

from src.ai.memory.memory_service import (
    MemoryService,
)

from src.core.logging import get_logger

logger = get_logger(__name__)


# ==========================================================
# Retrieved Context
# ==========================================================

@dataclass(slots=True)
class RetrievedContext:
    """
    Unified context returned to AIEngine.

    AIEngine never knows whether the context came from
    repository, documents, database, drive, etc.
    """

    context: list[str] = field(default_factory=list)

    sources: list[dict[str, Any]] = field(default_factory=list)

    metadata: dict[str, Any] = field(default_factory=dict)
    

    def add(
        self,
        *,
        content: str,
        source: dict[str, Any] | None = None,
    ) -> None:

        if content and content not in self.context:
            self.context.append(content)

        if source:
            self.sources.append(source)


    def update_metadata(
        self,
        **kwargs: Any,
    ) -> None:
        """
        Merge metadata from retrieval handlers.
        """

        self.metadata.update(kwargs)


# ==========================================================
# Retrieval Service
# ==========================================================

class RetrievalService:
    """
    Enterprise Retrieval Service.

    Responsibilities
    ----------------

    • Route requests

    • Call existing services

    • Merge results

    • Return unified context

    NOTE

    No LLM logic.

    No prompt building.

    No response generation.
    """

    def __init__(
        self,
        db: Session,
    ) -> None:

        self.db = db

        self.document_search = DocumentSearchTool()

        self.memory_service = MemoryService(db)

        self.google_drive = GoogleDriveService(
            GoogleDriveAuthService(db)
        )

        self._handlers = {
            KnowledgeSource.REPOSITORY: self._retrieve_repository,
            KnowledgeSource.FILE: self._retrieve_files,
            KnowledgeSource.DATABASE: self._retrieve_database,
            KnowledgeSource.STORAGE: self._retrieve_storage,
            KnowledgeSource.WEB: self._retrieve_web,
            KnowledgeSource.MEMORY: self._retrieve_memory,
        }


    def _add_context(
        self,
        result: RetrievedContext,
        *,
        content: str,
        source: dict[str, Any],
    ) -> None:
        """
        Add retrieved content and its source
        to the unified retrieval context.
        """

        result.add(
            content=content,
            source=source,
        )

    # ======================================================
    # Public
    # ======================================================

    async def retrieve(
        self,
        *,
        question: str,
        intent: IntentResult,
        user_id: int,
        conversation_id: str,
    ) -> RetrievedContext:

        logger.info(
            "Retrieval started | sources=%s",
            [source.value for source in intent.sources],
        )

        if not intent.sources:

            logger.info(
                "No retrieval sources requested.",
            )

            return RetrievedContext()

        result = RetrievedContext()

        for source in intent.sources:

            handler = self._handlers.get(source)

            if handler is None:

                logger.warning(
                    "No retrieval handler registered for %s",
                    source.value,
                )

                continue

            try:

                await handler(
                    result=result,
                    question=question,
                    intent=intent,
                    user_id=user_id,
                    conversation_id=conversation_id,
                )

            except Exception:

                logger.exception(
                    "Retrieval failed | source=%s user_id=%s conversation_id=%s",
                    source.value,
                    user_id,
                    conversation_id,
                )

        logger.info(
            "Retrieval completed | contexts=%d",
            len(result.context),
        )

        return result

    # ======================================================
    # Repository
    # ======================================================

    async def _retrieve_repository(
        self,
        *,
        result: RetrievedContext,
        question: str,
        intent: IntentResult,
        user_id: int,
        conversation_id: str,
    ) -> None:

        logger.info(
            "Retrieving source: %s",
            KnowledgeSource.REPOSITORY.value,
        )

        search_result = await self.document_search.execute(
            query=question,
            repository_id=intent.filters.get("repository_id"),
            knowledge_type="repository",
        )

        for source in search_result.get("sources", []):

            self._add_context(
                result,
                content=source.get("content", ""),
                source=source,
            )

        result.update_metadata(
            repository={
                "used": True,
                "found": search_result.get(
                    "documents_found",
                    False,
                ),
                "statistics": search_result.get(
                    "statistics",
                    {},
                ),
            },
        )

    # ======================================================
    # Documents
    # ======================================================

    async def _retrieve_files(
        self,
        *,
        result: RetrievedContext,
        question: str,
        intent: IntentResult,
        user_id: int,
        conversation_id: str,
    ) -> None:

        logger.info(
            "Retrieving source: %s",
            KnowledgeSource.FILE.value,
        )

        search_result = await self.document_search.execute(
            query=question,
            knowledge_type="document",
        )

        for source in search_result.get(
            "sources",
            [],
        ):

            self._add_context(
                result,
                content=source.get("content", ""),
                source=source,
            )

        result.update_metadata(
            document={
                "found": search_result.get(
                    "documents_found",
                    False,
                ),
                "statistics": search_result.get(
                    "statistics",
                    {},
                ),
            }
        )

    # ======================================================
    # Database
    # ======================================================

    async def _retrieve_database(
        self,
        *,
        result: RetrievedContext,
        question: str,
        intent: IntentResult,
        user_id: int,
        conversation_id: str,
    ) -> None:

        logger.info(
            "Retrieving source: %s",
            KnowledgeSource.DATABASE.value,
        )

        connection_id = intent.filters.get("connection_id")

        if not connection_id:

            logger.warning(
                "No database connection selected.",
            )

            return

        response = database_service.query(
            connection_id=connection_id,
            question=question,
        )

        context = json.dumps(
            {
                "sql": response.sql,
                "summary": response.summary,
                "rows": response.rows,
            },
            indent=2,
            default=str,
        )

        self._add_context(
            result,
            content=context,
            source={
                "type": "database",
                "connection_id": connection_id,
            },
        )

        result.update_metadata(
            database={
                "used": True,
                "rows": response.total_rows,
                "execution_time": response.execution_time,
                "visualization": response.visualization,
                "metrics": response.metrics,
                "insights": response.insights,
                "suggested_questions": response.suggested_questions,
            },
        )

    # ======================================================
    # Google Drive / Storage
    # ======================================================

    async def _retrieve_storage(
        self,
        *,
        result: RetrievedContext,
        question: str,
        intent: IntentResult,
        user_id: int,
        conversation_id: str,
    ) -> None:

        logger.info(
            "Retrieving source: %s",
            KnowledgeSource.STORAGE.value,
        )

        account_id = intent.filters.get("account_id")

        if not account_id:

            logger.warning(
                "No Google Drive account selected.",
            )

            return

        keyword = question.strip()

        response = self.google_drive.search_files(
            account_id=account_id,
            keyword=keyword,
        )

        files = response.get(
            "files",
            [],
        )

        for file in files:

            self._add_context(
                result,
                content=file.get(
                    "name",
                    "",
                ),
                source={
                    "type": "google_drive",
                    "file_id": file.get("id"),
                    "name": file.get("name"),
                    "mime_type": file.get("mimeType"),
                    "web_view_link": file.get("webViewLink"),
                },
            )

        result.update_metadata(
            storage={
                "used": True,
                "count": len(files),
            }
        )

    # ======================================================
    # Web
    # ======================================================

    async def _retrieve_web(
        self,
        *,
        result: RetrievedContext,
        question: str,
        intent: IntentResult,
        user_id: int,
        conversation_id: str,
    ) -> None:

        logger.info(
            "Retrieving source: %s",
            KnowledgeSource.WEB.value,
        )

        #
        # TODO
        #
        # Existing Web Search
        #

    # ======================================================
    # Memory
    # ======================================================

    async def _retrieve_memory(
        self,
        *,
        result: RetrievedContext,
        question: str,
        intent: IntentResult,
        user_id: int,
        conversation_id: str,
    ) -> None:

        logger.info(
            "Retrieving source: %s",
            KnowledgeSource.MEMORY.value,
        )

        history = await self.memory_service.get_history(
            conversation_id,
        )

        if not history:
            return

        history_text = "\n".join(
            message.get("content", "")
            for message in history
            if message.get("content")
        )

        self._add_context(
            result,
            content=history_text,
            source={
                "type": "memory",
                "conversation_id": conversation_id,
            },
        )

        result.update_metadata(
            memory={
                "used": True,
                "messages": len(history),
            },
        )