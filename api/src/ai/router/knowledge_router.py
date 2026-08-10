"""
Generic Enterprise Capability Router.

Pipeline
--------
Intent + request scope
        ↓
Capability selection
        ↓
Capability execution
        ↓
Normalized capability context

The router is intentionally domain agnostic.

It does NOT:
    - inspect natural-language keywords
    - perform retrieval itself
    - generate answers
    - generate SQL
    - contain domain-specific rules
    - contain GTUBE/test-file-specific rules

Routing principles
------------------
    - Explicit scopes are authoritative.
    - Structured intent is respected.
    - Uploaded-document retrieval can be enabled by configuration.
    - Multiple compatible capabilities may execute.
    - A failed capability does not stop other capabilities.
    - Web search can be explicitly requested or enabled by structured intent.
"""

from __future__ import annotations

import inspect
from typing import Any, Callable

from src.core.logging import get_logger
from src.modules.chat.constants.knowledge_sources import KnowledgeSource
from src.modules.chat.schemas.intent_result import IntentResult

logger = get_logger(__name__)


class KnowledgeRouter:
    """
    Generic enterprise capability router.

    The router decides which registered capabilities should execute.

    It does not know what the user is asking about.

    It operates on:

        - structured intent
        - explicit request scopes
        - registered capabilities
        - application configuration
    """

    def __init__(
        self,
        *,
        retrieval_service: Any = None,
        repository_service: Any = None,
        database_service: Any = None,
        google_drive_service: Any = None,
        ocr_service: Any = None,
        web_search_service: Any = None,
        memory_service: Any = None,
        workspace_service: Any = None,
        capabilities: dict[KnowledgeSource, Any] | None = None,
        default_file_search: bool = False,
        default_web_search: bool = False,
    ) -> None:

        self.retrieval_service = retrieval_service
        self.repository_service = repository_service
        self.database_service = database_service
        self.google_drive_service = google_drive_service
        self.ocr_service = ocr_service
        self.web_search_service = web_search_service
        self.memory_service = memory_service
        self.workspace_service = workspace_service

        self.default_file_search = default_file_search
        self.default_web_search = default_web_search

        # ======================================================
        # Capability Registry
        # ======================================================

        self.services: dict[
            KnowledgeSource,
            Any,
        ] = {
            # ======================================================
            # Knowledge Retrieval
            # ======================================================

            # Uploaded documents
            KnowledgeSource.FILE: retrieval_service,

            # Repository knowledge retrieval
            #
            # IMPORTANT:
            # RepositoryService handles repository lifecycle:
            # create/list/status/delete.
            #
            # RetrievalService handles repository CONTENT retrieval.
            KnowledgeSource.REPOSITORY: repository_service,

            # Database / SQL
            KnowledgeSource.DATABASE: database_service,

            # ======================================================
            # Other Knowledge Sources
            # ======================================================

            # Images / OCR / vision
            KnowledgeSource.MEDIA: ocr_service,

            # Google Drive
            KnowledgeSource.APPLICATION: google_drive_service,

            # Web
            KnowledgeSource.WEB: web_search_service,

            # Conversation memory
            KnowledgeSource.MEMORY: memory_service,

            # Storage
            KnowledgeSource.STORAGE: retrieval_service,
        }

        if capabilities:
            self.services.update(capabilities)

        logger.info(
            "KnowledgeRouter initialized | "
            "default_file_search=%s | "
            "default_web_search=%s | "
            "capabilities=%s",
            self.default_file_search,
            self.default_web_search,
            [
                source.value
                for source, service in self.services.items()
                if service is not None
            ],
        )

    # ==========================================================
    # PUBLIC
    # ==========================================================

    async def route(
        self,
        *,
        question: str,
        intent: IntentResult,
        **context: Any,
    ) -> dict[str, Any]:
        """
        Route a request to one or more capabilities.

        Source selection is based on:

            1. Explicit scopes
            2. Structured intent
            3. Configured defaults

        The router never performs natural-language
        keyword matching.
        """

        result = self._empty_context()

        question = (question or "").strip()

        if not question:

            logger.warning("KnowledgeRouter received empty question.")

            result["success"] = False

            result["errors"].append(
                {
                    "source": "router",
                    "error": "Question is empty.",
                }
            )

            return result

        # ------------------------------------------------------
        # Common context
        # ------------------------------------------------------

        context = {
            **context,
            "question": question,
        }

        # Explicit request-level web search is authoritative.
        # The router does not inspect the natural-language question.
        if bool(context.get("web_search", False)):
            logger.debug(
                "Explicit web search requested | question=%r",
                question,
            )

        # ------------------------------------------------------
        # Resolve capabilities
        # ------------------------------------------------------

        sources = self._resolve_sources(
            intent=intent,
            context=context,
        )

        logger.info(
            "Knowledge route | " "question=%r | intent=%s | sources=%s",
            question,
            self._intent_value(intent),
            [source.value for source in sources],
        )

        # ------------------------------------------------------
        # No source
        # ------------------------------------------------------

        if not sources:

            return await self._route_without_source(
                question=question,
                intent=intent,
                context=context,
                result=result,
            )

        # ------------------------------------------------------
        # Execute capabilities independently
        # ------------------------------------------------------

        for source in sources:

            service = self._resolve_service(
                source=source,
                intent=intent,
            )

            if service is None:

                logger.debug(
                    "Capability unavailable | source=%s",
                    source.value,
                )

                continue

            # A registered service may still have no executable method.
            # Treat that as an unavailable capability instead of failing
            # the whole chat request.
            if self._resolve_method(
                service=service,
                operation=getattr(intent, "operation", None),
            ) is None:

                logger.warning(
                    "Capability has no executable method | source=%s | service=%s",
                    source.value,
                    type(service).__name__,
                )

                continue

            try:

                logger.info(
                    "Capability execution START | " "source=%s | service=%s",
                    source.value,
                    type(service).__name__,
                )

                value = await self._execute(
                    service=service,
                    source=source,
                    question=question,
                    intent=intent,
                    context=context,
                )

                key = self._context_key(source)

                if key:
                    result[key] = value

                logger.info(
                    "Capability execution END | " "source=%s | result_type=%s",
                    source.value,
                    type(value).__name__,
                )

            except Exception as exc:

                logger.exception(
                    "Capability execution FAILED | source=%s",
                    source.value,
                )

                result["errors"].append(
                    {
                        "source": source.value,
                        "error": str(exc),
                    }
                )

                # One provider failure must never
                # stop the remaining providers.
                continue

        # ------------------------------------------------------
        # Final routing metadata
        # ------------------------------------------------------

        result["sources_used"] = [source.value for source in sources]

        result["success"] = True

        logger.info(
            "Knowledge route completed | " "sources_used=%s | errors=%s | success=%s",
            result["sources_used"],
            len(result["errors"]),
            result["success"],
        )

        return result

    # ==========================================================
    # SOURCE RESOLUTION
    # ==========================================================

    def _resolve_sources(
        self,
        *,
        intent: IntentResult,
        context: dict[str, Any],
    ) -> list[KnowledgeSource]:
        """
        Resolve capabilities without inspecting the question.

        Priority:

            1. Structured intent sources
            2. Explicit document scope
            3. Explicit repository scope
            4. Explicit database connection scope
            5. Explicit Drive scope
            5. Explicit image scope
            6. Explicit web request
            7. Structured web requirement
            9. Conversation memory
            10. Configured default file retrieval
            11. Configured default web retrieval

        Multiple compatible sources are allowed.

        Important:
        Explicit scopes are authoritative.

        A repository capability is allowed only when
        repository_id is actually supplied.
        """

        # ------------------------------------------------------
        # Initial structured intent sources
        # ------------------------------------------------------

        sources = list(
            self._unique_sources(
                getattr(
                    intent,
                    "sources",
                    None,
                )
            )
        )
        
        # ------------------------------------------------------
        # Explicit repository scope
        # ------------------------------------------------------

        repository_id = context.get("repository_id")

        if repository_id:
            # Repository-scoped requests should not be polluted
            # by unrelated uploaded-document retrieval.
            intent_sources = set(sources)

            if KnowledgeSource.REPOSITORY in intent_sources:
                sources = [KnowledgeSource.REPOSITORY]

        # ------------------------------------------------------
        # Explicit scopes
        # ------------------------------------------------------

        document_ids = context.get("document_ids")

        # Database access requires an application-controlled connection
        # identifier. The router never derives one from natural language.
        database_connection_id = (
            context.get("database_connection_id")
            or context.get("connection_id")
        )

        repository_id = context.get("repository_id")

        drive_file_ids = context.get("drive_file_ids")

        image_ids = context.get("image_ids")

        explicit_web_search = bool(
            context.get(
                "web_search",
                False,
            )
        )

        # ------------------------------------------------------
        # IMPORTANT:
        # Remove repository capability when no repository
        # scope was supplied.
        #
        # This prevents structured intent from accidentally
        # executing repository retrieval for generic questions.
        # ------------------------------------------------------

        # Repository access requires an explicit repository scope.
        # An intent mentioning "repository" alone must never execute
        # repository capability for a generic question.
        if not repository_id:

            sources = [
                source
                for source in sources
                if source != KnowledgeSource.REPOSITORY
            ]

        # ------------------------------------------------------
        # Memory
        # ------------------------------------------------------

        if self._is_memory_request(intent):

            self._add_source(
                sources,
                KnowledgeSource.MEMORY,
            )

        # ------------------------------------------------------
        # Documents
        # ------------------------------------------------------

        if document_ids:

            self._add_source(
                sources,
                KnowledgeSource.FILE,
            )

        # ------------------------------------------------------
        # Repository
        # ------------------------------------------------------

        if repository_id:

            self._add_source(
                sources,
                KnowledgeSource.REPOSITORY,
            )

        # ------------------------------------------------------
        # Database
        # ------------------------------------------------------

        # A semantic DATABASE intent is not sufficient by itself.
        # Execution requires an explicit application-controlled
        # connection identifier.
        if not database_connection_id:

            sources = [
                source
                for source in sources
                if source != KnowledgeSource.DATABASE
            ]
        elif KnowledgeSource.DATABASE in sources:

            self._add_source(
                sources,
                KnowledgeSource.DATABASE,
            )

        # ------------------------------------------------------
        # Google Drive
        # ------------------------------------------------------

        if drive_file_ids:

            self._add_source(
                sources,
                KnowledgeSource.APPLICATION,
            )

        # ------------------------------------------------------
        # Images
        # ------------------------------------------------------

        if image_ids:

            self._add_source(
                sources,
                KnowledgeSource.MEDIA,
            )

        # ------------------------------------------------------
        # Explicit Web
        # ------------------------------------------------------

        if explicit_web_search:

            self._add_source(
                sources,
                KnowledgeSource.WEB,
            )

        # ------------------------------------------------------
        # Structured Web Requirement
        # ------------------------------------------------------

        if self._intent_requires_web(intent):

            self._add_source(
                sources,
                KnowledgeSource.WEB,
            )


        # ------------------------------------------------------
        # Automatic document retrieval
        # ------------------------------------------------------
        #
        # Document retrieval must NOT be enabled globally for
        # every question.
        #
        # It is enabled only when:
        #
        # 1. Explicit document_ids are supplied, OR
        # 2. IntentDetector explicitly selects FILE, OR
        # 3. auto_file_search is explicitly enabled.
        #
        # This prevents unrelated questions such as:
        #
        #     "show me the LLM integration code"
        #
        # from retrieving an uploaded resume/PDF.
        # ------------------------------------------------------

        auto_file_search = context.get(
            "auto_file_search",
            self.default_file_search,
        )

        if (
            bool(auto_file_search)
            and self.services.get(KnowledgeSource.FILE) is not None
        ):
            self._add_source(
                sources,
                KnowledgeSource.FILE,
            )

        # ------------------------------------------------------
        # Automatic Web Retrieval
        #
        # Disabled by default.
        #
        # Can be enabled globally through:
        #
        #     default_web_search=True
        #
        # or per request:
        #
        #     auto_web_search=True
        #
        # This does NOT inspect question text.
        # ------------------------------------------------------

        auto_web_search = context.get(
            "auto_web_search",
            self.default_web_search,
        )

        if bool(auto_web_search) and self.services.get(KnowledgeSource.WEB) is not None:

            self._add_source(
                sources,
                KnowledgeSource.WEB,
            )

        return sources

    @staticmethod
    def _add_source(
        sources: list[KnowledgeSource],
        source: KnowledgeSource,
    ) -> None:

        if source not in sources:

            sources.append(source)

    # ==========================================================
    # WEB INTENT
    # ==========================================================

    @staticmethod
    def _intent_requires_web(
        intent: IntentResult,
    ) -> bool:
        """
        Determine whether structured intent requires Web.

        This method intentionally does not inspect the
        user's question.

        Supported intent representations:

            intent.requires_web
            intent.web_search
            intent.metadata["requires_web"]
            intent.metadata["web_search"]

        This keeps the router compatible with different
        IntentResult versions.
        """

        # ------------------------------------------------------
        # Direct structured fields
        # ------------------------------------------------------

        for field_name in (
            "requires_web",
            "web_search",
            "use_web",
        ):

            value = getattr(
                intent,
                field_name,
                None,
            )

            if isinstance(
                value,
                bool,
            ):

                if value:
                    return True

        # ------------------------------------------------------
        # Structured metadata
        # ------------------------------------------------------

        metadata = getattr(
            intent,
            "metadata",
            None,
        )

        if isinstance(
            metadata,
            dict,
        ):

            for field_name in (
                "requires_web",
                "web_search",
                "use_web",
            ):

                value = metadata.get(field_name)

                if isinstance(
                    value,
                    bool,
                ):

                    if value:
                        return True

        return False

    # ==========================================================
    # NO SOURCE
    # ==========================================================

    async def _route_without_source(
        self,
        *,
        question: str,
        intent: IntentResult,
        context: dict[str, Any],
        result: dict[str, Any],
    ) -> dict[str, Any]:
        """
        Fallback when no capability was selected.

        Memory is allowed as a fallback only when the
        structured intent represents a conversation request.
        """

        if not self._is_memory_request(intent):

            return result

        memory = self.services.get(KnowledgeSource.MEMORY)

        if memory is None:

            result["errors"].append(
                {
                    "source": KnowledgeSource.MEMORY.value,
                    "error": "Memory capability is not registered.",
                }
            )

            return result

        try:

            result["memory"] = await self._execute(
                service=memory,
                source=KnowledgeSource.MEMORY,
                question=question,
                intent=intent,
                context=context,
            )

            result["sources_used"] = [KnowledgeSource.MEMORY.value]

        except Exception as exc:

            logger.exception("Memory capability execution failed.")

            result["errors"].append(
                {
                    "source": KnowledgeSource.MEMORY.value,
                    "error": str(exc),
                }
            )

            result["success"] = False

        return result

    # ==========================================================
    # SERVICE RESOLUTION
    # ==========================================================

    def _resolve_service(
        self,
        *,
        source: KnowledgeSource,
        intent: IntentResult,
    ) -> Any:

        if self._is_workspace_operation(
            source=source,
            intent=intent,
        ):

            return self.workspace_service

        return self.services.get(source)

    def _is_workspace_operation(
        self,
        *,
        source: KnowledgeSource,
        intent: IntentResult,
    ) -> bool:

        if self.workspace_service is None:
            return False

        supports = getattr(
            self.workspace_service,
            "supports",
            None,
        )

        if not callable(supports):
            return False

        try:

            return bool(
                supports(
                    source=source,
                    operation=getattr(
                        intent,
                        "operation",
                        None,
                    ),
                )
            )

        except Exception:

            return False

    # ==========================================================
    # EXECUTION
    # ==========================================================

    async def _execute(
        self,
        *,
        service: Any,
        source: KnowledgeSource,
        question: str,
        intent: IntentResult,
        context: dict[str, Any],
    ) -> Any:
        """
        Execute a capability using its available operation.

        Preferred operation:

            intent.operation

        Generic fallback:

            execute
            retrieve
            search
            query

        Services receive only parameters supported by
        their method signatures.
        """

        operation = getattr(
            intent,
            "operation",
            None,
        )

        method = self._resolve_method(
            service=service,
            operation=operation,
        )

        if method is None:

            raise RuntimeError(
                "No executable capability found for " f"source '{source.value}'."
            )

        payload = self._request_payload(
            question=question,
            source=source,
            intent=intent,
            context=context,
        )

        arguments = self._supported_kwargs(
            method=method,
            values=payload,
        )

        logger.debug(
            "Executing capability | " "source=%s | method=%s | arguments=%s",
            source.value,
            getattr(
                method,
                "__name__",
                str(method),
            ),
            sorted(arguments.keys()),
        )

        value = method(**arguments)

        if inspect.isawaitable(value):

            return await value

        return value

    # ==========================================================
    # METHOD RESOLUTION
    # ==========================================================

    @staticmethod
    def _resolve_method(
        *,
        service: Any,
        operation: Any,
    ) -> Callable | None:

        operation_name = getattr(
            operation,
            "value",
            operation,
        )

        candidates: list[str] = []

        if operation_name:

            candidates.append(str(operation_name))

        candidates.extend(
            (
                "execute",
                "retrieve",
                "search",
                "query",
                # Common repository / knowledge capability aliases.
                "retrieve_repository",
                "search_repository",
                "get_repository_context",
                "get_context",
                # Common document / workspace aliases.
                "retrieve_documents",
                "search_documents",
            )
        )

        for name in dict.fromkeys(candidates):

            method = getattr(
                service,
                name,
                None,
            )

            if callable(method):

                return method

        return None

    # ==========================================================
    # REQUEST PAYLOAD
    # ==========================================================

    @staticmethod
    def _request_payload(
        *,
        question: str,
        source: KnowledgeSource,
        intent: IntentResult,
        context: dict[str, Any],
    ) -> dict[str, Any]:
        """
        Build one common request contract for every capability.

        Individual services receive only parameters that their
        method signature actually supports.

        WebSearchService receives:
            question
            query
            filters
            metadata

        The router intentionally does not create a
        WebSearchRequest object because WebSearchService owns
        the request-schema conversion.
        """

        metadata = getattr(
            intent,
            "metadata",
            None,
        )

        return {
            # --------------------------------------------------
            # Question
            # --------------------------------------------------
            "question": question,
            "query": question,
            # --------------------------------------------------
            # Routing
            # --------------------------------------------------
            "source": source.value,
            "intent": intent,
            "operation": getattr(
                intent,
                "operation",
                None,
            ),
            "sources": getattr(
                intent,
                "sources",
                None,
            ),
            "entities": getattr(
                intent,
                "entities",
                None,
            ),
            "filters": getattr(
                intent,
                "filters",
                None,
            ),
            "metadata": metadata,
            # --------------------------------------------------
            # Identity
            # --------------------------------------------------
            "user_id": context.get("user_id"),
            "organization_id": context.get("organization_id"),
            "account_id": context.get("account_id"),
            "workspace_id": context.get("workspace_id"),
            # --------------------------------------------------
            # Database resource scope
            # --------------------------------------------------
            "database_connection_id": (
                context.get("database_connection_id")
                or context.get("connection_id")
            ),
            "connection_id": (
                context.get("connection_id")
                or context.get("database_connection_id")
            ),
            # --------------------------------------------------
            # Conversation
            # --------------------------------------------------
            "conversation_id": context.get("conversation_id"),
            "message_id": context.get("message_id"),
            # --------------------------------------------------
            # Knowledge scopes
            # --------------------------------------------------
            "document_ids": context.get("document_ids"),
            "repository_id": context.get("repository_id"),
            "drive_file_ids": context.get("drive_file_ids"),
            "source_id": context.get("source_id"),
            # --------------------------------------------------
            # Retrieval
            # --------------------------------------------------
            "auto_file_search": context.get(
                "auto_file_search",
                False,
            ),
            # --------------------------------------------------
            # Web
            # --------------------------------------------------
            "web_search": context.get(
                "web_search",
                False,
            ),
            "auto_web_search": context.get(
                "auto_web_search",
                self_default_web_search(context),
            ),
            # NOTE:
            # Do not create WebSearchRequest here.
            #
            # WebSearchService.search() currently accepts:
            #
            #     question=
            #     query=
            #     filters=
            #     metadata=
            #
            # and internally creates WebSearchRequest.
            # --------------------------------------------------
            # --------------------------------------------------
            # Images
            # --------------------------------------------------
            "image_ids": context.get("image_ids"),
        }

    # ==========================================================
    # ARGUMENT ADAPTATION
    # ==========================================================

    @staticmethod
    def _supported_kwargs(
        *,
        method: Callable,
        values: dict[str, Any],
    ) -> dict[str, Any]:

        try:

            signature = inspect.signature(method)

        except (
            TypeError,
            ValueError,
        ):

            return {key: value for key, value in values.items() if value is not None}

        parameters = signature.parameters

        # ------------------------------------------------------
        # Service accepts **kwargs
        # ------------------------------------------------------

        if any(
            parameter.kind == inspect.Parameter.VAR_KEYWORD
            for parameter in parameters.values()
        ):

            return {key: value for key, value in values.items() if value is not None}

        # ------------------------------------------------------
        # Only pass supported parameters
        # ------------------------------------------------------

        return {
            key: value
            for key, value in values.items()
            if (key in parameters and value is not None)
        }

    # ==========================================================
    # INTENT
    # ==========================================================

    @staticmethod
    def _intent_value(
        intent: IntentResult,
    ) -> str | None:

        value = getattr(
            intent,
            "intent",
            None,
        )

        return getattr(
            value,
            "value",
            value,
        )

    # ==========================================================
    # MEMORY
    # ==========================================================

    @staticmethod
    def _is_memory_request(
        intent: IntentResult,
    ) -> bool:

        intent_value = KnowledgeRouter._intent_value(intent)

        return str(intent_value).lower() == "conversation"

    # ==========================================================
    # CONTEXT KEY
    # ==========================================================

    @staticmethod
    def _context_key(
        source: KnowledgeSource,
    ) -> str | None:

        return {
            KnowledgeSource.FILE: "documents",
            KnowledgeSource.MEDIA: "media",
            KnowledgeSource.ARCHIVE: "archive",
            KnowledgeSource.REPOSITORY: "repository",
            KnowledgeSource.DATABASE: "database",
            KnowledgeSource.STORAGE: "storage",
            KnowledgeSource.APPLICATION: "application",
            KnowledgeSource.API: "api",
            KnowledgeSource.WEB: "web",
            KnowledgeSource.LOCAL: "local",
            KnowledgeSource.MEMORY: "memory",
        }.get(source)

    # ==========================================================
    # SOURCES
    # ==========================================================

    @staticmethod
    def _unique_sources(
        sources: list[KnowledgeSource] | None,
    ) -> list[KnowledgeSource]:

        if not sources:
            return []

        return list(
            dict.fromkeys(
                source for source in sources if source != KnowledgeSource.UNKNOWN
            )
        )

    # ==========================================================
    # RESULT
    # ==========================================================

    @staticmethod
    def _empty_context() -> dict[str, Any]:

        return {
            "workspace": None,
            "documents": None,
            "media": None,
            "archive": None,
            "repository": None,
            "database": None,
            "storage": None,
            "application": None,
            "api": None,
            "web": None,
            "local": None,
            "memory": None,
            "sources_used": [],
            "errors": [],
            "success": True,
        }


def self_default_web_search(
    context: dict[str, Any],
) -> bool:
    """
    Safely expose the current Web-search configuration
    to capability implementations.

    This helper intentionally does not inspect the question.

    It only reads an explicit request-level setting.
    """

    return bool(
        context.get(
            "auto_web_search",
            False,
        )
    )