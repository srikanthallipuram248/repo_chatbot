"""
Enterprise Retrieval Service.

This service is the central knowledge-retrieval coordinator.

Supported knowledge:
    - Uploaded documents
    - Repositories
    - Databases
    - Google Drive
    - Conversation memory
    - Web providers

Design goals:
    - Generic question handling
    - No question-specific hardcoding
    - No GTUBE-specific logic
    - No file-name-specific logic
    - Respect explicit document/repository scopes
    - Automatically search uploaded documents
    - Preserve source metadata
    - Support future retrieval providers
    - Never generate the final AI answer
"""

from __future__ import annotations

import inspect
import json
from dataclasses import dataclass, field
from typing import Any, Callable

from sqlalchemy.orm import Session

from src.ai.memory.memory_service import MemoryService
from src.ai.tools.document_search_tool import DocumentSearchTool
from src.ai.services.image_understanding_service import ImageUnderstandingService
from src.core.logging import get_logger
from src.modules.chat.constants.knowledge_sources import KnowledgeSource
from src.modules.chat.schemas.intent_result import IntentResult
from src.modules.documents.models.document_model import Document
from src.modules.databases.services.database_service import (
    database_service,
)
from src.modules.integrations.google_drive.services.google_drive_auth_service import (
    GoogleDriveAuthService,
)
from src.modules.integrations.google_drive.services.google_drive_service import (
    GoogleDriveService,
)

logger = get_logger(__name__)


# ==========================================================
# Retrieved Context
# ==========================================================


@dataclass(slots=True)
class RetrievedContext:
    """
    Unified retrieval result.

    Every provider contributes to the same structure.

    Context:
        Actual text/data sent to the AI generation layer.

    Sources:
        Metadata used by the frontend to display citations.

    Metadata:
        Retrieval diagnostics and provider information.
    """

    context: list[str] = field(
        default_factory=list,
    )

    sources: list[dict[str, Any]] = field(
        default_factory=list,
    )

    metadata: dict[str, Any] = field(
        default_factory=dict,
    )

    def add(
        self,
        *,
        content: str,
        source: dict[str, Any] | None = None,
    ) -> None:
        """
        Add unique context while preserving source metadata.
        """

        if not isinstance(content, str):
            content = str(content)

        content = content.strip()

        if not content:
            return

        if content not in self.context:
            self.context.append(content)

            if source:
                self.sources.append(source)

        elif source:
            # Preserve additional source metadata even when
            # the same content came from another provider.
            if source not in self.sources:
                self.sources.append(source)

    def update_metadata(
        self,
        **kwargs: Any,
    ) -> None:
        self.metadata.update(kwargs)


# ==========================================================
# Retrieval Service
# ==========================================================


class RetrievalService:
    """
    Enterprise retrieval coordinator.

    Responsibilities
    ----------------
    1. Resolve knowledge sources.
    2. Respect explicit document scopes.
    3. Respect explicit repository scopes.
    4. Search uploaded documents.
    5. Search repositories.
    6. Search databases.
    7. Search Google Drive.
    8. Search web when a provider is available.
    9. Load conversation memory.
    10. Normalize all provider results.
    11. Preserve source metadata.
    12. Never generate the final AI answer.

    Important:
        Retrieval and answer generation are separate concerns.
    """

    def __init__(
        self,
        db: Session,
        *,
        web_provider: Any | None = None,
    ) -> None:

        self.db = db

        # --------------------------------------------------
        # Document search
        # --------------------------------------------------

        self.document_search = DocumentSearchTool(db)

        # --------------------------------------------------
        # Image understanding
        #
        # Images are processed directly through OCR + vision.
        # They must not be forced through text retrieval.
        # --------------------------------------------------

        self.image_understanding = ImageUnderstandingService(
            db=db,
        )

        # --------------------------------------------------
        # Conversation memory
        # --------------------------------------------------

        self.memory_service = MemoryService(db)

        # --------------------------------------------------
        # Google Drive
        # --------------------------------------------------

        self.google_drive = GoogleDriveService(
            GoogleDriveAuthService(db),
        )

        # --------------------------------------------------
        # Optional web provider
        #
        # Keep this dependency optional so the application
        # continues working when web search is disabled.
        # --------------------------------------------------

        self.web_provider = web_provider

        # --------------------------------------------------
        # Source Handler Registry
        # --------------------------------------------------

        self._handlers: dict[
            KnowledgeSource,
            Callable[..., Any],
        ] = {
            KnowledgeSource.REPOSITORY:
                self._retrieve_repository,

            KnowledgeSource.FILE:
                self._retrieve_files,

            KnowledgeSource.MEDIA:
                self._retrieve_media,

            KnowledgeSource.DATABASE:
                self._retrieve_database,

            KnowledgeSource.STORAGE:
                self._retrieve_storage,

            KnowledgeSource.WEB:
                self._retrieve_web,

            KnowledgeSource.MEMORY:
                self._retrieve_memory,
        }

        logger.info(
            "RetrievalService initialized | handlers=%s | web=%s",
            [
                source.value
                for source in self._handlers
            ],
            self.web_provider is not None,
        )

    # ==========================================================
    # Public API
    # ==========================================================

    async def retrieve(
        self,
        *,
        question: str,
        intent: IntentResult,
        user_id: int,
        conversation_id: str,
        document_ids: list[int] | None = None,
        image_ids: list[int] | None = None,
        repository_id: str | None = None,
        filters: dict[str, Any] | None = None,
        auto_file_search: bool = True,
    ) -> RetrievedContext:
        """
        Retrieve enterprise knowledge for any user question.

        Explicit document selection always enables document retrieval.

        Explicit repository selection always enables repository retrieval.

        Uploaded documents are automatically searched when
        auto_file_search=True.

        No question-specific rules exist here.
        """

        question = (
            question or ""
        ).strip()

        result = RetrievedContext()

        if not question:
            result.update_metadata(
                retrieval_attempted=False,
                retrieval_skipped=True,
                reason="empty_question",
            )

            return result

        # --------------------------------------------------
        # Normalize explicit document/image scopes
        # --------------------------------------------------
        # Uploaded images live in the documents table too, but they
        # require direct OCR + vision processing rather than text RAG.
        # Split mixed scopes once so the FILE handler never receives
        # image document IDs.

        normal_document_ids, detected_image_ids = (
            self._split_document_ids(document_ids)
        )

        effective_image_ids = list(image_ids or [])
        for image_id in detected_image_ids:
            if image_id not in effective_image_ids:
                effective_image_ids.append(image_id)

        effective_document_ids = (
            normal_document_ids
            if document_ids is not None
            else None
        )

        # When the caller explicitly selected only image documents,
        # do not let automatic file search add the generic FILE source.
        effective_auto_file_search = auto_file_search
        if document_ids and not normal_document_ids:
            effective_auto_file_search = False
        elif image_ids and not document_ids:
            # An explicit image scope should not silently trigger a
            # repository-wide uploaded-document search.
            effective_auto_file_search = False

        # --------------------------------------------------
        # Resolve sources
        # --------------------------------------------------

        sources = self._resolve_sources(
            intent=intent,
            document_ids=effective_document_ids,
            image_ids=effective_image_ids,
            repository_id=repository_id,
            filters=filters,
            auto_file_search=effective_auto_file_search,
        )

        logger.info(
            "==================================================",
        )
        logger.info(
            "RETRIEVAL START",
        )
        logger.info(
            "Question: %s",
            question,
        )
        logger.info(
            "Intent sources: %s",
            [
                source.value
                for source in (
                    intent.sources or []
                )
            ],
        )
        logger.info(
            "Resolved sources: %s",
            [
                source.value
                for source in sources
            ],
        )

        logger.info(
            "Resolved media scope | image_ids=%s | media_enabled=%s",
            effective_image_ids,
            KnowledgeSource.MEDIA in sources,
        )
        logger.info(
            "Document IDs: %s",
            effective_document_ids,
        )
        logger.info(
            "Image IDs: %s",
            effective_image_ids,
        )
        logger.info(
            "Repository ID: %s",
            repository_id,
        )
        logger.info(
            "Auto file search: %s",
            auto_file_search,
        )
        logger.info(
            "==================================================",
        )

        if not sources:
            result.update_metadata(
                sources_requested=[],
                contexts_retrieved=0,
                sources_retrieved=0,
                retrieval_attempted=False,
                retrieval_skipped=True,
            )

            return result

        # --------------------------------------------------
        # Execute each provider independently
        # --------------------------------------------------

        for source in sources:

            handler = self._handlers.get(
                source,
            )

            if handler is None:
                logger.warning(
                    "No retrieval handler registered | source=%s",
                    source.value,
                )
                continue

            try:
                logger.info(
                    "Executing retrieval handler | source=%s",
                    source.value,
                )

                await handler(
                    result=result,
                    question=question,
                    intent=intent,
                    user_id=user_id,
                    conversation_id=conversation_id,
                    document_ids=effective_document_ids,
                    image_ids=effective_image_ids,
                    repository_id=repository_id,
                    filters=filters,
                )

                logger.info(
                    "Retrieval handler completed | "
                    "source=%s | contexts=%d | sources=%d",
                    source.value,
                    len(result.context),
                    len(result.sources),
                )

            except Exception as exc:
                logger.exception(
                    "Retrieval failed | "
                    "source=%s | user_id=%s | conversation_id=%s",
                    source.value,
                    user_id,
                    conversation_id,
                )

                result.metadata.setdefault(
                    "errors",
                    [],
                ).append(
                    {
                        "source": source.value,
                        "message": str(exc),
                    },
                )

        # --------------------------------------------------
        # Final metadata
        # --------------------------------------------------

        result.metadata[
            "sources_requested"
        ] = [
            source.value
            for source in sources
        ]

        result.metadata[
            "contexts_retrieved"
        ] = len(result.context)

        result.metadata[
            "sources_retrieved"
        ] = len(result.sources)

        result.metadata[
            "retrieval_attempted"
        ] = True

        result.metadata[
            "documents_found"
        ] = any(
            self._is_document_source(source)
            for source in result.sources
        )

        result.metadata[
            "repository_found"
        ] = any(
            source.get("type") == "repository"
            for source in result.sources
        )

        result.metadata[
            "drive_found"
        ] = any(
            source.get("type") == "drive"
            for source in result.sources
        )

        result.metadata[
            "web_found"
        ] = any(
            source.get("type") == "web"
            for source in result.sources
        )

        result.metadata[
            "memory_found"
        ] = any(
            source.get("type") == "memory"
            for source in result.sources
        )

        logger.info(
            "==================================================",
        )
        logger.info(
            "RETRIEVAL COMPLETED",
        )
        logger.info(
            "Contexts: %d",
            len(result.context),
        )
        logger.info(
            "Sources: %d",
            len(result.sources),
        )
        logger.info(
            "Documents found: %s",
            result.metadata.get(
                "documents_found",
                False,
            ),
        )
        logger.info(
            "==================================================",
        )

        return result

    # ==========================================================
    # Source Resolution
    # ==========================================================

    @staticmethod
    def _resolve_sources(
        *,
        intent: IntentResult,
        document_ids: list[int] | None,
        image_ids: list[int] | None,
        repository_id: str | None,
        filters: dict[str, Any] | None,
        auto_file_search: bool,
    ) -> list[KnowledgeSource]:
        """
        Resolve the capabilities requested by the semantic intent.

        This method does not inspect question text. It only applies
        application-controlled scope constraints.

        Structural requirements:
        - repository retrieval requires repository_id
        - database retrieval requires connection_id
        - unknown/unregistered sources are ignored later by the handler map
        - explicit file/image scopes enable their respective capabilities
        """

        requested = list(intent.sources or [])
        merged_filters = dict(intent.filters or {})
        merged_filters.update(filters or {})

        sources: list[KnowledgeSource] = []

        for source in requested:
            if source == KnowledgeSource.UNKNOWN:
                continue

            if source == KnowledgeSource.REPOSITORY and not repository_id:
                continue

            if source == KnowledgeSource.DATABASE and not merged_filters.get(
                "connection_id"
            ):
                continue

            if source not in sources:
                sources.append(source)

        if document_ids and KnowledgeSource.FILE not in sources:
            sources.append(KnowledgeSource.FILE)

        if image_ids and KnowledgeSource.MEDIA not in sources:
            sources.append(KnowledgeSource.MEDIA)

        if repository_id and KnowledgeSource.REPOSITORY not in sources:
            sources.append(KnowledgeSource.REPOSITORY)

        if auto_file_search and KnowledgeSource.FILE not in sources:
            sources.append(KnowledgeSource.FILE)

        return [
            source
            for source in dict.fromkeys(sources)
            if source in {
                KnowledgeSource.FILE,
                KnowledgeSource.MEDIA,
                KnowledgeSource.REPOSITORY,
                KnowledgeSource.DATABASE,
                KnowledgeSource.STORAGE,
                KnowledgeSource.WEB,
                KnowledgeSource.MEMORY,
            }
        ]

    # ==========================================================
    # Document Search Adapter
    # ==========================================================

    async def _execute_document_search(
        self,
        *,
        question: str,
        knowledge_type: str | None = None,
        document_ids: list[int] | None = None,
        image_ids: list[int] | None = None,
        repository_id: str | None = None,
        filters: dict[str, Any] | None = None,
        user_id: int | None = None,
    ) -> dict[str, Any]:
        """
        Execute DocumentSearchTool using only the arguments
        supported by its current implementation.

        This allows the retrieval layer to remain compatible
        with evolving DocumentSearchTool signatures.
        """

        payload: dict[str, Any] = {
            "query": question,
            "question": question,
            "knowledge_type": knowledge_type,
            "document_ids": document_ids,
            "image_ids": image_ids,
            "repository_id": repository_id,
            "filters": filters,
            "user_id": user_id,
        }

        method = getattr(
            self.document_search,
            "execute",
            None,
        )

        if not callable(method):
            raise RuntimeError(
                "DocumentSearchTool.execute() "
                "is not available."
            )

        arguments = self._supported_kwargs(
            method=method,
            values=payload,
        )

        logger.info(
            "DocumentSearchTool.execute | "
            "knowledge_type=%s | document_ids=%s | "
            "repository_id=%s | arguments=%s",
            knowledge_type,
            document_ids,
            repository_id,
            list(arguments.keys()),
        )

        response = method(
            **arguments,
        )

        if inspect.isawaitable(response):
            response = await response

        if not isinstance(
            response,
            dict,
        ):
            logger.warning(
                "DocumentSearchTool returned unsupported response type=%s",
                type(response).__name__,
            )

            return {
                "context": "",
                "sources": [],
                "documents": [],
                "documents_found": False,
                "statistics": {},
            }

        documents = response.get(
            "documents",
            [],
        )

        if not isinstance(
            documents,
            list,
        ):
            documents = []

        logger.info(
            "DocumentSearchTool result | "
            "knowledge_type=%s | documents=%d | documents_found=%s",
            knowledge_type,
            len(documents),
            response.get(
                "documents_found",
                False,
            ),
        )

        # --------------------------------------------------
        # Retrieval diagnostics
        # --------------------------------------------------

        for index, document in enumerate(
            documents[:10],
            start=1,
        ):

            if not isinstance(
                document,
                dict,
            ):
                continue

            logger.info(
                "Candidate #%d | "
                "document_id=%s | chunk_id=%s | "
                "filename=%s | hybrid=%s | "
                "vector=%s | bm25=%s | "
                "reranker=%s | final=%s",
                index,
                document.get("document_id"),
                document.get("chunk_id"),
                document.get("filename"),
                document.get("hybrid_score"),
                document.get("vector_score"),
                document.get("bm25_score"),
                document.get("reranker_score"),
                document.get("final_score"),
            )

        return response

    # ==========================================================
    # Media / Images
    # ==========================================================

    async def _retrieve_media(
        self,
        *,
        result: RetrievedContext,
        question: str,
        intent: IntentResult,
        user_id: int,
        conversation_id: str,
        document_ids: list[int] | None = None,
        image_ids: list[int] | None = None,
        repository_id: str | None = None,
        filters: dict[str, Any] | None = None,
    ) -> None:
        """
        Analyze uploaded images directly through OCR + vision.

        Image processing is intentionally separate from document RAG.
        This method does NOT call DocumentSearchTool.

        Pipeline::

            image/document id
                -> documents.file_path
                -> ImageUnderstandingService
                -> OCR + vision provider
                -> RetrievedContext
                -> AI generation
        """

        requested_image_ids = list(
            image_ids or []
        )

        # Be defensive when this handler is called directly with
        # document_ids containing image records. Normally retrieve()
        # already performs this split.
        if document_ids:
            _, detected_image_ids = (
                self._split_document_ids(document_ids)
            )

            for image_id in detected_image_ids:
                if image_id not in requested_image_ids:
                    requested_image_ids.append(image_id)

        if not requested_image_ids:
            logger.info(
                "MEDIA UNDERSTANDING SKIPPED | no image IDs"
            )

            result.update_metadata(
                media={
                    "used": False,
                    "found": False,
                    "count": 0,
                    "reason": "image_ids_missing",
                }
            )

            return

        logger.info(
            "MEDIA UNDERSTANDING START | "
            "question=%s | image_ids=%s | user_id=%s",
            question,
            requested_image_ids,
            user_id,
        )

        try:
            image_result = await self.image_understanding.analyze(
                image_ids=requested_image_ids,
                question=question,
            )
        except Exception as exc:
            logger.exception(
                "Image understanding failed | image_ids=%s",
                requested_image_ids,
            )

            result.update_metadata(
                media={
                    "used": True,
                    "found": False,
                    "count": 0,
                    "image_ids": requested_image_ids,
                    "error": str(exc),
                }
            )

            return

        extracted_text = str(
            getattr(
                image_result,
                "extracted_text",
                "",
            )
            or ""
        ).strip()

        visual_analysis = str(
            getattr(
                image_result,
                "visual_analysis",
                "",
            )
            or ""
        ).strip()

        image_metadata = getattr(
            image_result,
            "metadata",
            {},
        )

        if not isinstance(
            image_metadata,
            dict,
        ):
            image_metadata = {}

        # Use the first selected image as the primary source metadata.
        # The combined OCR/vision evidence may represent multiple images.
        primary_image_id = requested_image_ids[0]
        primary_filename = self._get_document_filename(
            primary_image_id,
        )

        if extracted_text:
            self._add_context(
                result=result,
                content=(
                    "Image OCR text:\n"
                    + extracted_text
                ),
                source={
                    "type": "media",
                    "document_id": primary_image_id,
                    "filename": primary_filename,
                    "knowledge_type": "media",
                    "mime_type": "image",
                },
            )

        if visual_analysis:
            self._add_context(
                result=result,
                content=(
                    "Image visual analysis:\n"
                    + visual_analysis
                ),
                source={
                    "type": "media",
                    "document_id": primary_image_id,
                    "filename": primary_filename,
                    "knowledge_type": "media",
                    "mime_type": "image",
                },
            )

        has_content = bool(
            extracted_text or visual_analysis
        )

        if not has_content:
            message = str(
                getattr(
                    image_result,
                    "message",
                    "",
                )
                or "No useful information could be extracted from the image."
            ).strip()

            self._add_context(
                result=result,
                content=(
                    "Image analysis result:\n"
                    + message
                ),
                source={
                    "type": "media",
                    "document_id": primary_image_id,
                    "filename": primary_filename,
                    "knowledge_type": "media",
                },
            )

        result.update_metadata(
            media={
                "used": True,
                "found": has_content,
                "count": len(requested_image_ids),
                "image_ids": requested_image_ids,
                "ocr_available": bool(extracted_text),
                "vision_available": bool(visual_analysis),
                "image_type": getattr(
                    image_result,
                    "image_type",
                    "unknown",
                ),
                "ocr_confidence": getattr(
                    image_result,
                    "ocr_confidence",
                    0.0,
                ),
                "vision_confidence": getattr(
                    image_result,
                    "vision_confidence",
                    0.0,
                ),
                "analysis": image_metadata,
            }
        )

        logger.info(
            "MEDIA UNDERSTANDING COMPLETED | "
            "image_ids=%s | ocr=%s | vision=%s",
            requested_image_ids,
            bool(extracted_text),
            bool(visual_analysis),
        )

    # ==========================================================
    # Repository
    # ==========================================================

    async def _retrieve_repository(
        self,
        *,
        result: RetrievedContext,
        question: str,
        intent: IntentResult,
        user_id: int,
        conversation_id: str,
        document_ids: list[int] | None = None,
        image_ids: list[int] | None = None,
        repository_id: str | None = None,
        filters: dict[str, Any] | None = None,
    ) -> None:

        repository_scope = (
            repository_id
            or intent.filters.get(
                "repository_id",
            )
        )

        if not repository_scope:
            logger.warning(
                "Repository retrieval requested "
                "but repository_id is missing.",
            )

            result.update_metadata(
                repository={
                    "used": False,
                    "available": False,
                    "reason": "repository_id_missing",
                },
            )

            return

        search_result = (
            await self._execute_document_search(
                question=question,
                repository_id=repository_scope,
                knowledge_type="repository",
                user_id=user_id,
            )
        )

        self._append_search_results(
            result=result,
            search_result=search_result,
        )

        result.update_metadata(
            repository={
                "used": True,
                "available": True,
                "repository_id": repository_scope,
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

    # ==========================================================
    # Documents
    # ==========================================================

    async def _retrieve_files(
        self,
        *,
        result: RetrievedContext,
        question: str,
        intent: IntentResult,
        user_id: int,
        conversation_id: str,
        document_ids: list[int] | None = None,
        image_ids: list[int] | None = None,
        repository_id: str | None = None,
        filters: dict[str, Any] | None = None,
    ) -> None:

        # Image records must never enter text-document RAG.
        normal_document_ids, detected_image_ids = (
            self._split_document_ids(document_ids)
        )

        if detected_image_ids:
            logger.info(
                "DOCUMENT RETRIEVAL EXCLUDED IMAGE IDs | "
                "image_ids=%s",
                detected_image_ids,
            )

        if not normal_document_ids and document_ids:
            result.update_metadata(
                document={
                    "used": False,
                    "requested_ids": document_ids,
                    "found": False,
                    "count": 0,
                    "reason": "image_documents_are_media",
                }
            )
            return

        logger.info(
            "DOCUMENT RETRIEVAL START | "
            "question=%s | document_ids=%s | user_id=%s",
            question,
            normal_document_ids if document_ids is not None else None,
            user_id,
        )

        search_result = await self._execute_document_search(
            question=question,
            knowledge_type="document",
            document_ids=(
                normal_document_ids
                if document_ids is not None
                else None
            ),
            user_id=user_id,
        )

        self._append_search_results(
            result=result,
            search_result=search_result,
        )

        documents = search_result.get(
            "documents",
            [],
        )

        if not isinstance(
            documents,
            list,
        ):
            documents = []

        result.update_metadata(
            document={
                "used": True,
                "requested_ids": (
                    normal_document_ids
                    if document_ids is not None
                    else []
                ),
                "found": search_result.get(
                    "documents_found",
                    False,
                ),
                "count": len(documents),
                "statistics": search_result.get(
                    "statistics",
                    {},
                ),
            }
        )

        if not documents:
            logger.warning(
                "DOCUMENT RETRIEVAL RETURNED ZERO DOCUMENTS | "
                "question=%s | document_ids=%s",
                question,
                normal_document_ids if document_ids is not None else None,
            )
        else:
            logger.info(
                "DOCUMENT RETRIEVAL SUCCESS | "
                "documents=%d | contexts=%d",
                len(documents),
                len(result.context),
            )

    # ==========================================================
    # Search Result Normalization
    # ==========================================================

    def _append_search_results(
        self,
        *,
        result: RetrievedContext,
        search_result: dict[str, Any],
    ) -> None:
        """
        Normalize DocumentSearchTool results.

        The ranked document/chunk results are treated as
        authoritative retrieval evidence.
        """

        documents = search_result.get(
            "documents",
            [],
        )

        if not isinstance(
            documents,
            list,
        ):
            logger.warning(
                "Search result documents are not a list.",
            )
            return

        added = 0

        for document in documents:

            if not isinstance(
                document,
                dict,
            ):
                continue

            content = (
                document.get("text")
                or document.get("content")
                or document.get("chunk_text")
                or ""
            )

            if not isinstance(
                content,
                str,
            ):
                content = str(content)

            content = content.strip()

            if not content:
                continue

            source = self._normalize_source(
                document,
            )

            self._add_context(
                result=result,
                content=content,
                source=source,
            )

            added += 1

        result.update_metadata(
            retrieval={
                "documents_added": added,
                "retrieved_documents": len(
                    documents,
                ),
                "search_statistics": (
                    search_result.get(
                        "statistics",
                        {},
                    )
                ),
            },
        )

        logger.info(
            "Search results appended | "
            "retrieved=%d | added=%d",
            len(documents),
            added,
        )

    # ==========================================================
    # Image / Document Scope Helpers
    # ==========================================================

    def _split_document_ids(
        self,
        document_ids: list[int] | None,
    ) -> tuple[list[int], list[int]]:
        """
        Split document IDs into normal documents and image documents.

        The documents table is the source of truth for MIME type.
        Image documents are routed to the media/vision pipeline and
        normal documents are routed to text retrieval.
        """

        if not document_ids:
            return [], []

        normal_ids: list[int] = []
        image_ids: list[int] = []

        for document_id in document_ids:
            try:
                document = (
                    self.db.query(Document)
                    .filter(
                        Document.id == int(document_id)
                    )
                    .first()
                )
            except Exception:
                logger.exception(
                    "Failed to inspect document type | id=%s",
                    document_id,
                )
                normal_ids.append(document_id)
                continue

            if document is None:
                logger.warning(
                    "Document not found while resolving type | id=%s",
                    document_id,
                )
                normal_ids.append(document_id)
                continue

            # --------------------------------------------------
            # Detect image documents robustly.
            #
            # Some uploaded-image records may have a missing/empty
            # MIME type depending on how the upload endpoint stores
            # metadata. In that case, fall back to the stored file
            # extension / original filename / file path.
            #
            # This is important because image documents must go to
            # MEDIA -> ImageUnderstandingService -> OCR + Vision,
            # never to text-document RAG.
            # --------------------------------------------------

            if self._is_image_document(document):
                image_ids.append(int(document_id))
                logger.info(
                    "IMAGE DOCUMENT DETECTED | id=%s | "
                    "mime_type=%s | filename=%s",
                    document_id,
                    getattr(document, "mime_type", None),
                    (
                        getattr(document, "original_file_name", None)
                        or getattr(document, "title", None)
                    ),
                )
            else:
                normal_ids.append(int(document_id))

        return normal_ids, image_ids

    @staticmethod
    def _is_image_document(
        document: Document,
    ) -> bool:
        """
        Determine whether a Document record represents an image.

        MIME type is preferred, but uploaded records are allowed to
        fall back to filename/extension/path metadata. This prevents
        image uploads from accidentally entering text RAG when the
        upload record does not contain a MIME type.

        Supported image formats:
            jpg, jpeg, png, webp, bmp, gif, tif, tiff
        """

        image_extensions = {
            ".jpg",
            ".jpeg",
            ".png",
            ".webp",
            ".bmp",
            ".gif",
            ".tif",
            ".tiff",
        }

        # 1. MIME type is the strongest signal.
        mime_type = str(
            getattr(document, "mime_type", None) or ""
        ).strip().lower()

        if mime_type.startswith("image/"):
            return True

        # 2. Check common stored filename fields.
        candidate_names = (
            getattr(document, "original_file_name", None),
            getattr(document, "file_name", None),
            getattr(document, "filename", None),
            getattr(document, "title", None),
            getattr(document, "file_path", None),
            getattr(document, "path", None),
        )

        for value in candidate_names:
            if not value:
                continue

            try:
                suffix = (
                    __import__("pathlib")
                    .Path(str(value))
                    .suffix
                    .lower()
                )
            except (TypeError, ValueError):
                continue

            if suffix in image_extensions:
                return True

        return False

    def _get_document_filename(
        self,
        document_id: int,
    ) -> str | None:
        """Return the original filename for an uploaded document."""

        try:
            document = (
                self.db.query(Document)
                .filter(
                    Document.id == int(document_id)
                )
                .first()
            )
        except Exception:
            logger.exception(
                "Failed to resolve document metadata | id=%s",
                document_id,
            )
            return None

        if document is None:
            return None

        return (
            document.original_file_name
            or document.title
        )

    # ==========================================================
    # Source Normalization
    # ==========================================================

    @staticmethod
    def _normalize_source(
        document: dict[str, Any],
    ) -> dict[str, Any]:
        """
        Convert provider metadata into the frontend's
        stable ChatSource-compatible representation.
        """

        knowledge_type = (
            document.get(
                "knowledge_type",
            )
            or document.get(
                "source_type",
            )
            or "document"
        )

        # Normalize backend names to frontend source names.
        if knowledge_type in {
            "google_drive",
            "google-drive",
            "storage",
        }:
            source_type = "drive"

        elif knowledge_type in {
            "repo",
            "code",
        }:
            source_type = "repository"

        else:
            source_type = knowledge_type

        return {
            "type": source_type,

            "document_id": document.get(
                "document_id",
            ),

            "chunk_id": document.get(
                "chunk_id",
            ),

            "chunk_index": document.get(
                "chunk_index",
            ),

            "filename": (
                document.get("filename")
                or document.get("original_file_name")
                or document.get("file_name")
                or document.get("title")
            ),

            "title": document.get(
                "title",
            ),

            "file_type": document.get(
                "file_type",
            ),

            "extension": document.get(
                "extension",
            ),

            "mime_type": document.get(
                "mime_type",
            )
            or document.get(
                "mimeType",
            ),

            "page": document.get(
                "page",
            ),

            "page_number": (
                document.get("page_number")
                or document.get("page")
            ),

            "repository_id": document.get(
                "repository_id",
            ),

            "drive_file_id": (
                document.get("drive_file_id")
                or document.get("file_id")
            ),

            "url": (
                document.get("url")
                or document.get("webViewLink")
            ),

            "preview_url": document.get(
                "preview_url",
            ),

            "thumbnail": (
                document.get("thumbnail")
                or document.get("thumbnailLink")
            ),

            "score": RetrievalService._first_score(
                document,
            ),

            "final_score": document.get(
                "final_score",
            ),

            "reranker_score": document.get(
                "reranker_score",
            ),

            "hybrid_score": document.get(
                "hybrid_score",
            ),

            "vector_score": document.get(
                "vector_score",
            ),

            "bm25_score": document.get(
                "bm25_score",
            ),

            "rrf_score": document.get(
                "rrf_score",
            ),
        }

    @staticmethod
    def _first_score(
        document: dict[str, Any],
    ) -> float:

        score_fields = (
            "final_score",
            "reranker_score",
            "hybrid_score",
            "vector_score",
            "bm25_normalized",
            "rrf_score",
            "score",
        )

        for field in score_fields:

            value = document.get(
                field,
            )

            if value is None:
                continue

            try:
                return float(value)

            except (
                TypeError,
                ValueError,
            ):
                continue

        return 0.0

    # ==========================================================
    # Database
    # ==========================================================

    async def _retrieve_database(
        self,
        *,
        result: RetrievedContext,
        question: str,
        intent: IntentResult,
        user_id: int,
        conversation_id: str,
        document_ids: list[int] | None = None,
        image_ids: list[int] | None = None,
        repository_id: str | None = None,
        filters: dict[str, Any] | None = None,
    ) -> None:

        connection_id = intent.filters.get(
            "connection_id",
        )

        if not connection_id:
            logger.warning(
                "Database retrieval requested "
                "but connection_id is missing.",
            )

            result.update_metadata(
                database={
                    "used": False,
                    "available": False,
                    "reason": "connection_id_missing",
                },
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
            result=result,
            content=context,
            source={
                "type": "database",
                "connection_id": connection_id,
            },
        )

        result.update_metadata(
            database={
                "used": True,
                "available": True,
                "rows": response.total_rows,
                "execution_time": (
                    response.execution_time
                ),
                "visualization": (
                    response.visualization
                ),
                "metrics": response.metrics,
                "insights": response.insights,
                "suggested_questions": (
                    response.suggested_questions
                ),
            },
        )

    # ==========================================================
    # Google Drive / Storage
    # ==========================================================

    async def _retrieve_storage(
        self,
        *,
        result: RetrievedContext,
        question: str,
        intent: IntentResult,
        user_id: int,
        conversation_id: str,
        document_ids: list[int] | None = None,
        image_ids: list[int] | None = None,
        repository_id: str | None = None,
        filters: dict[str, Any] | None = None,
    ) -> None:
        """
        Search Google Drive metadata.

        Important:
            Imported Google Drive documents should normally flow
            through DocumentProcessor and therefore become searchable
            through the document retrieval pipeline.

        Direct Drive search is retained for files that have not yet
        been imported/indexed.
        """

        account_id = (
            (filters or {}).get("account_id")
            or intent.filters.get("account_id")
        )

        response = self.google_drive.search(
            query=question,
            user_id=user_id,
            account_id=(
                int(account_id)
                if account_id is not None
                else None
            ),
        )

        files = response.get(
            "files",
            [],
        )

        if not isinstance(
            files,
            list,
        ):
            files = []

        for file in files:

            if not isinstance(
                file,
                dict,
            ):
                continue

            mime_type = file.get(
                "mimeType",
            )

            # Do not expose folders as knowledge sources.
            if self.google_drive.is_folder(
                mime_type or "",
            ):
                continue

            name = file.get(
                "name",
                "",
            )

            if not name:
                continue

            self._add_context(
                result=result,
                content=(
                    f"Google Drive file: {name}"
                ),
                source={
                    "type": "drive",
                    "drive_file_id": file.get(
                        "id",
                    ),
                    "filename": name,
                    "title": name,
                    "mime_type": mime_type,
                    "url": file.get(
                        "webViewLink",
                    ),
                    "thumbnail": file.get(
                        "thumbnailLink",
                    ),
                },
            )

        result.update_metadata(
            storage={
                "used": True,
                "available": True,
                "count": len(files),
            },
        )

        logger.info(
            "Google Drive metadata retrieval completed | files=%d",
            len(files),
        )

    # ==========================================================
    # Web
    # ==========================================================

    async def _retrieve_web(
        self,
        *,
        result: RetrievedContext,
        question: str,
        intent: IntentResult,
        user_id: int,
        conversation_id: str,
        document_ids: list[int] | None = None,
        image_ids: list[int] | None = None,
        repository_id: str | None = None,
        filters: dict[str, Any] | None = None,
    ) -> None:
        """
        Execute the configured web provider.

        The provider is intentionally injected into RetrievalService.

        This prevents the retrieval layer from being coupled to
        a specific search vendor.
        """

        if self.web_provider is None:
            logger.warning(
                "WEB RETRIEVAL REQUESTED "
                "but no web provider is configured.",
            )

            result.update_metadata(
                web={
                    "used": False,
                    "available": False,
                    "reason": "web_provider_not_configured",
                },
            )

            return

        try:
            response = await self._call_provider(
                self.web_provider,
                question=question,
                user_id=user_id,
                conversation_id=conversation_id,
                intent=intent,
            )

            self._append_generic_provider_results(
                result=result,
                response=response,
                default_type="web",
            )

            result.update_metadata(
                web={
                    "used": True,
                    "available": True,
                    "results": len(
                        result.sources,
                    ),
                },
            )

        except Exception as exc:
            logger.exception(
                "Web retrieval failed.",
            )

            result.update_metadata(
                web={
                    "used": False,
                    "available": True,
                    "error": str(exc),
                },
            )

            raise

    # ==========================================================
    # Memory
    # ==========================================================

    async def _retrieve_memory(
        self,
        *,
        result: RetrievedContext,
        question: str,
        intent: IntentResult,
        user_id: int,
        conversation_id: str,
        document_ids: list[int] | None = None,
        image_ids: list[int] | None = None,
        repository_id: str | None = None,
        filters: dict[str, Any] | None = None,
    ) -> None:

        history = (
            await self.memory_service.get_history(
                conversation_id,
            )
        )

        if not history:
            result.update_metadata(
                memory={
                    "used": False,
                    "messages": 0,
                },
            )

            return

        history_parts: list[str] = []

        for message in history:

            if not isinstance(
                message,
                dict,
            ):
                continue

            content = message.get(
                "content",
                "",
            )

            if not content:
                continue

            history_parts.append(
                str(content).strip()
            )

        history_text = "\n".join(
            part
            for part in history_parts
            if part
        )

        if not history_text:
            return

        self._add_context(
            result=result,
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

    # ==========================================================
    # Generic Provider Helpers
    # ==========================================================

    async def _call_provider(
        self,
        provider: Any,
        *,
        question: str,
        user_id: int,
        conversation_id: str,
        intent: IntentResult,
    ) -> Any:
        """
        Call a provider without forcing one specific provider API.

        Supported conventional method names:

            search()
            execute()
            retrieve()
            query()
        """

        method = None

        for method_name in (
            "search",
            "execute",
            "retrieve",
            "query",
        ):
            candidate = getattr(
                provider,
                method_name,
                None,
            )

            if callable(candidate):
                method = candidate
                break

        if method is None:
            raise RuntimeError(
                "Configured retrieval provider does not expose "
                "search(), execute(), retrieve(), or query()."
            )

        values = {
            "query": question,
            "question": question,
            "user_id": user_id,
            "conversation_id": conversation_id,
            "intent": intent,
        }

        arguments = self._supported_kwargs(
            method=method,
            values=values,
        )

        response = method(
            **arguments,
        )

        if inspect.isawaitable(
            response,
        ):
            response = await response

        return response

    def _append_generic_provider_results(
        self,
        *,
        result: RetrievedContext,
        response: Any,
        default_type: str,
    ) -> None:
        """
        Normalize common web/provider response formats.

        Supported result containers:

            list
            {"results": [...]}
            {"sources": [...]}
            {"documents": [...]}
            {"items": [...]}
            {"context": [...]}
        """

        if response is None:
            return

        items: list[Any] = []

        if isinstance(
            response,
            list,
        ):
            items = response

        elif isinstance(
            response,
            dict,
        ):
            for key in (
                "results",
                "sources",
                "documents",
                "items",
                "context",
            ):
                value = response.get(
                    key,
                )

                if isinstance(
                    value,
                    list,
                ):
                    items = value
                    break

            if not items and isinstance(
                response.get("answer"),
                str,
            ):
                items = [
                    response,
                ]

        else:
            items = [
                response,
            ]

        for item in items:

            if isinstance(
                item,
                str,
            ):
                content = item
                source = {
                    "type": default_type,
                }

            elif isinstance(
                item,
                dict,
            ):
                content = (
                    item.get("content")
                    or item.get("text")
                    or item.get("snippet")
                    or item.get("description")
                    or item.get("answer")
                    or ""
                )

                source = {
                    "type": (
                        item.get("type")
                        or default_type
                    ),
                    "title": item.get(
                        "title",
                    )
                    or item.get(
                        "name",
                    ),
                    "url": item.get(
                        "url",
                    )
                    or item.get(
                        "link",
                    ),
                    "snippet": item.get(
                        "snippet",
                    ),
                    "score": self._first_score(
                        item,
                    ),
                }

            else:
                content = str(item)

                source = {
                    "type": default_type,
                }

            if not content:
                continue

            self._add_context(
                result=result,
                content=str(content),
                source=source,
            )

    # ==========================================================
    # Context
    # ==========================================================

    @staticmethod
    def _add_context(
        *,
        result: RetrievedContext,
        content: str,
        source: dict[str, Any],
    ) -> None:

        before = len(
            result.context,
        )

        result.add(
            content=content,
            source=source,
        )

        after = len(
            result.context,
        )

        if after > before:
            logger.debug(
                "Context added | type=%s | "
                "document_id=%s | chunk_id=%s",
                source.get("type"),
                source.get("document_id"),
                source.get("chunk_id"),
            )

    # ==========================================================
    # Source Helpers
    # ==========================================================

    @staticmethod
    def _is_document_source(
        source: dict[str, Any],
    ) -> bool:

        source_type = source.get(
            "type",
        )

        return source_type in {
            "document",
            "file",
        }

    # ==========================================================
    # Generic Method Adapter
    # ==========================================================

    @staticmethod
    def _supported_kwargs(
        *,
        method: Callable[..., Any],
        values: dict[str, Any],
    ) -> dict[str, Any]:

        try:
            signature = inspect.signature(
                method,
            )

        except (
            TypeError,
            ValueError,
        ):
            return {
                key: value
                for key, value in values.items()
                if value is not None
            }

        parameters = signature.parameters

        accepts_kwargs = any(
            parameter.kind
            == inspect.Parameter.VAR_KEYWORD
            for parameter in parameters.values()
        )

        if accepts_kwargs:
            return {
                key: value
                for key, value in values.items()
                if value is not None
            }

        return {
            key: value
            for key, value in values.items()
            if (
                key in parameters
                and value is not None
            )
        }