from __future__ import annotations

import time
from typing import Any

from sqlalchemy.orm import Session

from src.ai.evaluation.context_evaluator import ContextEvaluator
from src.ai.langgraph.graph import ChatGraph
from src.ai.pricing.token_cost_calculator import TokenCostCalculator
from src.ai.retrieval.retrieval_service import RetrievalService
from src.ai.router.knowledge_router import KnowledgeRouter
from src.ai.tools.document_search_tool import DocumentSearchTool
from src.core.logging import get_logger

from src.modules.ai_mode.models.ai_usage_model import AIUsage
from src.modules.ai_mode.repositories.ai_usage_repository import (
    AIUsageRepository,
)
from src.modules.ai_mode.services.ai_settings_service import (
    AISettingsService,
)

from src.modules.chat.schemas.responses.chat_response import (
    ChatResponse,
    ResponseContent,
    SourceResponse,
)
from src.modules.chat.schemas.responses.response_types import ResponseType
from src.modules.chat.services.intent_detector import intent_detector

from src.modules.documents.repositories.document_repository import (
    DocumentRepository,
)

from src.modules.repositories.services.repository_service import (
    RepositoryService,
)

from src.modules.repositories.services.repository_search_service import (
    RepositorySearchService,
)

from src.modules.web_search.schemas.web_search_request import (
    WebSearchRequest,
)
from src.modules.web_search.services.web_search_service import (
    WebSearchService,
)

from src.modules.workspace.services.workspace_service import (
    WorkspaceService,
)

from src.ai.services.image_understanding_service import (
    ImageUnderstandingService
)

from src.ai.query.query_normalizer import (
    query_normalizer,
)
from src.ai.query.query_rewriter import (
    query_rewriter,
)


logger = get_logger(__name__)


class AIEngine:
    """
    Central AI orchestration layer.

    Flow
    ----
        Question
            ↓
        AI Settings
            ↓
        Intent Detection
            ↓
        Knowledge Router
            ↓
        Retrieval / Repository / Database /
        Storage / Memory / Web
            ↓
        Unified Context
            ↓
        Context Evaluation
            ↓
        Optional Web Enrichment
            ↓
        ChatGraph
            ↓
        GenerationNode
            ↓
        AI Provider
            ↓
        ChatResponse

    Responsibilities
    ----------------
    - Load AI configuration.
    - Understand the request.
    - Route knowledge access.
    - Combine retrieved context.
    - Generate the final answer.
    - Normalize sources.
    - Persist usage.

    This class intentionally does NOT:
    - inspect question keywords.
    - identify filenames.
    - identify image names.
    - implement database queries.
    - implement document queries.
    - implement business rules.
    - implement provider-specific generation.
    """

    # ----------------------------------------------------------
    # Shared services
    # ----------------------------------------------------------

    _graph = ChatGraph()
    _web_search_service = WebSearchService()
    _context_evaluator = ContextEvaluator()

    def __init__(
        self,
        db: Session,
    ) -> None:

        self.db = db

        self.graph = self._graph
        self.web_search_service = (
            self._web_search_service
        )
        self.context_evaluator = (
            self._context_evaluator
        )
        
        self.query_normalizer = query_normalizer
        self.query_rewriter = query_rewriter

        # ------------------------------------------------------
        # AI configuration
        # ------------------------------------------------------

        self.settings_service = AISettingsService()

        self.usage_repository = (
            AIUsageRepository()
        )

        # ------------------------------------------------------
        # Knowledge services
        # ------------------------------------------------------

        self.retrieval_service = RetrievalService(
            db=db,
        )

        # Dynamic repository/document retrieval.
        #
        # This is intentionally repository-agnostic. The active
        # repository_id is supplied at request time and is used as a
        # retrieval filter. No repository name, filename, question, or
        # dashboard content is hardcoded here.
        self.document_search_tool = DocumentSearchTool(db)

        self.repository_service = RepositoryService(
            db=db,
        )

        self.repository_search_service = RepositorySearchService(
            db=db,
        )

        self.document_repository = DocumentRepository(
            db,
        )

        self.workspace_service = WorkspaceService(
            document_repository=self.document_repository,
        )

        # ------------------------------------------------------
        # Central knowledge router
        # ------------------------------------------------------

        self.image_understanding_service = ImageUnderstandingService(db=db)

        self.knowledge_router = KnowledgeRouter(
            retrieval_service=self.retrieval_service,
            repository_service=self.repository_search_service,
            web_search_service=self.web_search_service,
            ocr_service=self.image_understanding_service,
            workspace_service=self.workspace_service,
        )

    # ==========================================================
    # Execute
    # ==========================================================

    async def execute(
        self,
        *,
        user_id: int,
        conversation_id: str,
        question: str,
        history: list,
        document_ids: list[int] | None = None,
        image_ids: list[int] | None = None,
        repository_id: str | None = None,
        database_connection_id: str | None = None,
        web_search: bool = False,
    ) -> ChatResponse:

        started = time.perf_counter()

        usage: dict[str, Any] = {}

        original_question = (question or "").strip()

        if not original_question:
            raise ValueError("Question cannot be empty.")

        normalized_query = self.query_normalizer.normalize(
            original_question
        )

        question = normalized_query.normalized

        if not question:
            raise ValueError(
                "Question cannot be empty."
            )

        history_context = self._history_context(history)

        logger.debug(
            "Query normalized | changed=%s | original=%s | normalized=%s",
            normalized_query.changed,
            original_question,
            question,
        )

        try:

            # ==================================================
            # 1. AI Settings
            # ==================================================

            ai_settings = (
                self.settings_service.get_or_create_settings(
                    db=self.db,
                    user_id=user_id,
                )
            )

            logger.info(
                "AI settings loaded | provider=%s model=%s enabled=%s",
                ai_settings.provider,
                ai_settings.model,
                ai_settings.enabled,
            )

            # ==================================================
            # 2. Intent Detection
            # ==================================================

            intent = await intent_detector.detect(
                question,
                context=history_context,
                document_ids=document_ids,
                image_ids=image_ids,
                repository_id=repository_id,
                database_connection_id=database_connection_id,
            )

            logger.info(
                "Intent detected | intent=%s "
                "operation=%s sources=%s confidence=%.2f",
                self._value(intent.intent),
                self._value(intent.operation),
                [
                    self._value(source)
                    for source in intent.sources
                ],
                intent.confidence,
            )

            # ==================================================
            # 3. Knowledge Routing
            # ==================================================
            #
            # Repository questions are handled directly by the
            # repository retrieval service when repository_id
            # is present.
            #
            # IMPORTANT:
            # Repository dashboard data is NOT answer context.
            # Questions about implementation must use indexed
            # repository code chunks.
            #

            if repository_id:
                route = await self._route_repository_question(
                    question=question,
                    repository_id=repository_id,
                )

                logger.info(
                    "Repository knowledge route selected | "
                    "repository_id=%s | keys=%s",
                    repository_id,
                    list(route.keys()),
                )

            else:
                route = await self.knowledge_router.route(
                    question=question,
                    intent=intent,
                    user_id=user_id,
                    conversation_id=conversation_id,
                    document_ids=document_ids,
                    image_ids=image_ids,
                    repository_id=repository_id,
                    database_connection_id=database_connection_id,
                    web_search=web_search,
                )

                logger.debug(
                    "Knowledge route completed | keys=%s",
                    list(route.keys()),
                )

            # ==================================================
            # 4. Collect Unified Knowledge
            # ==================================================

            (
                context,
                sources,
                metadata,
            ) = self._collect_route(
                route
            )

            # --------------------------------------------------
            # Retrieval Query Fallback
            # --------------------------------------------------
            # Keep the user's original question for generation.
            # Query rewriting is only used to improve retrieval
            # when a knowledge-oriented request returns weak
            # evidence.
            retrieval_query = question

            if self._should_retry_retrieval(
                intent=intent,
                context=context,
                sources=sources,
                metadata=metadata,
            ):
                rewritten_query = await self._rewrite_for_retrieval(
                    query=question,
                    context=history_context,
                )

                if rewritten_query != question:
                    if repository_id:
                        retry_route = await self._route_repository_question(
                            question=rewritten_query,
                            repository_id=repository_id,
                        )
                    else:
                        retry_route = await self.knowledge_router.route(
                            question=rewritten_query,
                            intent=intent,
                            user_id=user_id,
                            conversation_id=conversation_id,
                            document_ids=document_ids,
                            image_ids=image_ids,
                            repository_id=repository_id,
                            database_connection_id=database_connection_id,
                            web_search=web_search,
                        )

                    (
                        retry_context,
                        retry_sources,
                        retry_metadata,
                    ) = self._collect_route(
                        retry_route
                    )

                    if self._is_better_retrieval_result(
                        current_context=context,
                        current_sources=sources,
                        retry_context=retry_context,
                        retry_sources=retry_sources,
                    ):
                        context = retry_context
                        sources = retry_sources
                        self._merge_metadata(
                            metadata,
                            retry_metadata,
                        )
                        retrieval_query = rewritten_query

                        logger.info(
                            "Retrieval retry selected | original=%s | rewritten=%s",
                            question,
                            rewritten_query,
                        )
                    else:
                        logger.debug(
                            "Retrieval retry discarded | original=%s | rewritten=%s",
                            question,
                            rewritten_query,
                        )

            metadata["original_query"] = original_question
            metadata["normalized_query"] = question
            metadata["query_normalized"] = normalized_query.changed
            metadata["retrieval_query"] = retrieval_query

            # ==================================================
            # 5. Explicit Web Search
            # ==================================================

            if web_search:

                (
                    context,
                    sources,
                ) = await self._enrich_with_web(
                    question=question,
                    context=context,
                    sources=sources,
                    metadata=metadata,
                )

            # ==================================================
            # 6. Repository Metadata
            # ==================================================

            self._add_repository_metadata(
                metadata=metadata,
                repository_id=repository_id,
            )

            # ==================================================
            # 7. Knowledge State
            # ==================================================

            documents_found = bool(
                context.strip()
            )

            metadata["documents_found"] = (
                documents_found
            )

            metadata["context_characters"] = len(
                context
            )

            metadata["source_count"] = len(
                sources
            )

            # ==================================================
            # 8. Generate Answer
            # ==================================================

            if ai_settings.enabled:

                raw = await self._generate_answer(
                    question=question,
                    history=history,
                    context=context,
                    sources=sources,
                    metadata=metadata,
                    settings=ai_settings,
                    web_search=web_search,
                )

                usage = raw.get(
                    "usage",
                    {},
                )

                answer = str(
                    raw.get(
                        "answer",
                        "",
                    )
                    or ""
                ).strip()

                final_sources = (
                    raw.get("sources")
                    or sources
                )

                generation_metadata = raw.get(
                    "metadata"
                )

                if isinstance(
                    generation_metadata,
                    dict,
                ):

                    metadata.update(
                        generation_metadata
                    )

            else:

                answer = context

                if not answer:

                    answer = (
                        "I couldn't find relevant "
                        "information for this request."
                    )

                final_sources = sources

            # ==================================================
            # 9. Response Type
            # ==================================================

            response_type = (
                self._response_type(
                    metadata
                )
            )

            # ==================================================
            # 10. Build Response
            # ==================================================

            result = self._build_response(
                answer=answer,
                sources=final_sources,
                documents_found=documents_found,
                response_type=response_type,
                metadata=metadata,
            )

            # ==================================================
            # 11. Save Usage
            # ==================================================

            self._save_usage_safe(
                user_id=user_id,
                conversation_id=conversation_id,
                settings=ai_settings,
                usage=usage,
                response_time_ms=self._elapsed(
                    started
                ),
            )

            logger.info(
                "AI request completed | "
                "conversation=%s | "
                "sources=%d | "
                "context=%s | "
                "time=%dms",
                conversation_id,
                len(result.sources),
                documents_found,
                self._elapsed(started),
            )

            return result

        except Exception:

            logger.exception(
                "AI Engine execution failed."
            )

            raise

    # ==========================================================
    # Streaming
    # ==========================================================

    async def stream(
        self,
        *,
        user_id: int,
        conversation_id: str,
        question: str,
        history: list,
        document_ids: list[int] | None = None,
        image_ids: list[int] | None = None,
        repository_id: str | None = None,
        database_connection_id: str | None = None,
        web_search: bool = False,
    ):
        """
        Streaming-compatible AI execution.

        The current ChatGraph generation contract returns
        the completed generation result. Therefore this method
        emits the final answer as one token event.

        Later, true provider token streaming can be introduced
        without changing ChatService.
        """

        result = await self.execute(
            user_id=user_id,
            conversation_id=conversation_id,
            question=question,
            history=history,
            document_ids=document_ids,
            image_ids=image_ids,
            repository_id=repository_id,
            database_connection_id=database_connection_id,
            web_search=web_search,
        )

        yield {
            "type": "token",
            "content": result.answer,
        }

        yield {
            "type": "sources",
            "content": result.sources,
        }

        yield {
            "type": "metadata",
            "content": {
                **(
                    result.metadata
                    if isinstance(
                        result.metadata,
                        dict,
                    )
                    else {}
                ),
                "documents_found": (
                    result.documents_found
                ),
                "response_type": self._value(
                    result.response_type
                ),
                "actions": result.actions,
                "sources_count": len(
                    result.sources
                ),
            },
        }

        yield {
            "type": "done",
            "content": None,
        }

    # ==========================================================
    # Repository Routing
    # ==========================================================

    async def _route_repository_question(
        self,
        *,
        question: str,
        repository_id: str,
    ) -> dict[str, Any]:
        """
        Retrieve actual indexed repository source-code evidence.

        IMPORTANT:
        Repository dashboard data is presentation/overview data. It must
        never become the answer context for an implementation question.

        The active repository_id is supplied dynamically by the chat request.
        DocumentSearchTool then applies that repository_id as a retrieval
        filter and searches the indexed repository chunks using the normal
        hybrid-search + reranking pipeline.

        This keeps the route generic for:
            GitHub
            GitLab
            ZIP uploads
            future repository providers

        provided they are indexed into the same knowledge/retrieval layer.
        """

        repository_id = str(repository_id or "").strip()

        if not repository_id:
            return {
                "repository": {
                    "context": "",
                    "sources": [],
                    "metadata": {
                        "knowledge_type": "repository",
                        "repository_used": False,
                    },
                }
            }

        try:
            result = await self.document_search_tool.execute(
                query=question,
                repository_id=repository_id,
                limit=50,
                top_k=8,
            )

        except Exception:
            logger.exception(
                "Dynamic repository retrieval failed | repository_id=%s",
                repository_id,
            )

            # Do not silently fall back to dashboard data. A repository
            # source-code question must either receive indexed code evidence
            # or continue without repository context.
            return {
                "repository": {
                    "context": "",
                    "sources": [],
                    "metadata": {
                        "knowledge_type": "repository",
                        "repository_used": True,
                        "repository_id": repository_id,
                        "repository_evidence_available": False,
                        "repository_retrieval_error": True,
                    },
                }
            }

        if not isinstance(result, dict):
            result = {}

        context = self._join_context(
            result.get("context")
        )

        sources = result.get("sources") or []

        metadata = result.get("metadata")
        if not isinstance(metadata, dict):
            metadata = {}

        statistics = result.get("statistics")
        if isinstance(statistics, dict):
            metadata["repository_retrieval"] = statistics

        documents = result.get("documents") or []

        metadata.update(
            {
                "knowledge_type": "repository",
                "repository_used": True,
                "repository_id": repository_id,
                "repository_evidence_available": bool(
                    context.strip()
                ),
                "repository_result_count": len(documents),
                "repository_documents_found": bool(
                    result.get("documents_found")
                ),
            }
        )

        logger.info(
            "Dynamic repository retrieval completed | "
            "repository_id=%s | documents=%d | sources=%d | context=%d",
            repository_id,
            len(documents),
            len(sources),
            len(context),
        )

        return {
            "repository": {
                "context": context,
                "sources": sources,
                "metadata": metadata,
            }
        }

    # ==========================================================
    # Route Collection
    # ==========================================================

    def _collect_route(
        self,
        route: dict[str, Any],
    ) -> tuple[
        str,
        list,
        dict[str, Any],
    ]:

        contexts: list[str] = []
        sources: list = []
        metadata: dict[str, Any] = {}

        for key, value in route.items():

            if value is None:
                continue

            self._collect_value(
                value=value,
                key=key,
                contexts=contexts,
                sources=sources,
                metadata=metadata,
            )

        return (
            "\n\n".join(
                item
                for item in contexts
                if item
            ),
            self._unique_sources(
                sources
            ),
            metadata,
        )
    
    

    # ==========================================================
    # Route Value Collector
    # ==========================================================

    def _collect_value(
        self,
        *,
        value: Any,
        key: str,
        contexts: list[str],
        sources: list,
        metadata: dict[str, Any],
    ) -> None:
        """
        Normalize a capability response into generation context.

        Every knowledge provider can return a different response object.
        The generation layer must never receive the Python representation
        of a provider object (for example ``provider=...``).

        Supported generic response shapes include:

        - context / sources / metadata objects
        - WebSearchResponse-like objects with answer / results
        - dictionaries containing context / answer / sources / data
        - strings and collections
        - scalar values
        """

        if value is None:
            return

        # ------------------------------------------------------
        # Capability objects with context / sources / metadata
        # ------------------------------------------------------

        has_context_contract = hasattr(value, "context")
        has_sources_contract = hasattr(value, "sources")
        has_metadata_contract = hasattr(value, "metadata")

        if has_context_contract:
            context = getattr(value, "context", None)

            if context:
                text = self._join_context(context)

                if text:
                    contexts.append(text)

        if has_sources_contract:
            result_sources = getattr(value, "sources", None)

            if isinstance(result_sources, (list, tuple)):
                sources.extend(result_sources)

        if has_metadata_contract:
            result_metadata = getattr(value, "metadata", None)

            if isinstance(result_metadata, dict):
                self._merge_metadata(
                    metadata,
                    result_metadata,
                )

        # ------------------------------------------------------
        # WebSearchResponse-like object
        # ------------------------------------------------------
        #
        # Web search responses do not expose ``context``. They expose
        # ``answer`` and ``results``. Without this normalization they
        # reach the generic fallback below and become:
        #
        #     provider='tavily' query='...' ...
        #
        # That raw Python representation is exactly what should never
        # be sent to the LLM as the user-visible answer.
        # ------------------------------------------------------

        if (
            hasattr(value, "results")
            and hasattr(value, "answer")
        ):
            self._collect_web_response(
                value=value,
                key=key,
                contexts=contexts,
                sources=sources,
                metadata=metadata,
            )
            return

        # If the object already satisfied the context contract, it has
        # been normalized above. Do not stringify the object.
        if (
            has_context_contract
            or has_sources_contract
            or has_metadata_contract
        ):
            if key:
                knowledge = metadata.setdefault(
                    "knowledge",
                    [],
                )

                if key not in knowledge:
                    knowledge.append(key)

            return

        # ------------------------------------------------------
        # Dictionary response
        # ------------------------------------------------------

        if isinstance(value, dict):
            context = value.get("context")

            if context:
                text = self._join_context(context)

                if text:
                    contexts.append(text)

            result_sources = value.get("sources")

            if isinstance(result_sources, list):
                sources.extend(result_sources)

            result_metadata = value.get("metadata")

            if isinstance(result_metadata, dict):
                self._merge_metadata(
                    metadata,
                    result_metadata,
                )

            # Generic WebSearchResponse serialized as a dictionary.
            if "results" in value and isinstance(
                value.get("results"),
                list,
            ):
                self._collect_web_dictionary(
                    value=value,
                    key=key,
                    contexts=contexts,
                    sources=sources,
                    metadata=metadata,
                )

            data = value.get("data")

            if data is not None:
                formatted = self._format_data(data)

                if formatted:
                    contexts.append(formatted)

            answer = value.get("answer")

            if answer and "results" not in value:
                contexts.append(str(answer).strip())

            if key:
                knowledge = metadata.setdefault(
                    "knowledge",
                    [],
                )

                if key not in knowledge:
                    knowledge.append(key)

            return

        # ------------------------------------------------------
        # String
        # ------------------------------------------------------

        if isinstance(value, str):
            text = value.strip()

            if text:
                contexts.append(text)

            return

        # ------------------------------------------------------
        # Collection
        # ------------------------------------------------------

        if isinstance(value, (list, tuple, set)):
            text = self._join_context(list(value))

            if text:
                contexts.append(text)

            return

        # ------------------------------------------------------
        # Scalar
        # ------------------------------------------------------

        if isinstance(value, (int, float, bool)):
            contexts.append(f"{key}: {value}")

            knowledge = metadata.setdefault(
                "knowledge",
                [],
            )

            if key not in knowledge:
                knowledge.append(key)

            return

        # ------------------------------------------------------
        # Generic fallback
        # ------------------------------------------------------

        # Only stringify genuinely unknown scalar/object responses.
        # Known capability response contracts must be handled above.
        text = str(value).strip()

        if text:
            contexts.append(text)

    @staticmethod
    def _collect_web_response(
        *,
        value: Any,
        key: str,
        contexts: list[str],
        sources: list,
        metadata: dict[str, Any],
    ) -> None:
        """Normalize a WebSearchResponse-like object."""

        answer = getattr(value, "answer", None)
        results = getattr(value, "results", None) or []
        provider = getattr(value, "provider", None)
        query = getattr(value, "query", None)
        success = getattr(value, "success", True)
        error = getattr(value, "error", None)

        if not success:
            if error:
                metadata["web_error"] = str(error)
            return

        metadata["web_used"] = True
        metadata["web_provider"] = (
            str(provider) if provider else None
        )
        metadata["web_query"] = (
            str(query) if query else None
        )
        metadata["web_result_count"] = len(results)

        if answer:
            contexts.append(
                "Web search summary:\n"
                + str(answer).strip()
            )

        normalized_sources: list[dict[str, Any]] = []
        result_contexts: list[str] = []

        for index, item in enumerate(results, start=1):
            title = getattr(item, "title", None) or "Untitled result"
            url = getattr(item, "url", None) or ""
            content = getattr(item, "content", None) or ""
            score = getattr(item, "score", None)

            if content:
                result_contexts.append(
                    f"Web result {index}: {title}\n"
                    f"Source: {url}\n"
                    f"Content: {str(content).strip()}"
                )

            normalized_sources.append(
                {
                    "type": "web",
                    "knowledge_type": "web",
                    "title": str(title),
                    "url": str(url),
                    "score": score,
                }
            )

        if result_contexts:
            contexts.append(
                "Web search sources:\n\n"
                + "\n\n".join(result_contexts)
            )

        sources.extend(normalized_sources)

        if key:
            knowledge = metadata.setdefault(
                "knowledge",
                [],
            )

            if key not in knowledge:
                knowledge.append(key)

    @staticmethod
    def _collect_web_dictionary(
        *,
        value: dict[str, Any],
        key: str,
        contexts: list[str],
        sources: list,
        metadata: dict[str, Any],
    ) -> None:
        """Normalize a serialized WebSearchResponse dictionary."""

        answer = value.get("answer")
        results = value.get("results") or []

        metadata["web_used"] = True
        metadata["web_provider"] = value.get("provider")
        metadata["web_query"] = value.get("query")
        metadata["web_result_count"] = len(results)

        if answer:
            contexts.append(
                "Web search summary:\n"
                + str(answer).strip()
            )

        result_contexts: list[str] = []

        for index, item in enumerate(results, start=1):
            if not isinstance(item, dict):
                continue

            title = item.get("title") or "Untitled result"
            url = item.get("url") or ""
            content = item.get("content") or ""
            score = item.get("score")

            if content:
                result_contexts.append(
                    f"Web result {index}: {title}\n"
                    f"Source: {url}\n"
                    f"Content: {str(content).strip()}"
                )

            sources.append(
                {
                    "type": "web",
                    "knowledge_type": "web",
                    "title": str(title),
                    "url": str(url),
                    "score": score,
                }
            )

        if result_contexts:
            contexts.append(
                "Web search sources:\n\n"
                + "\n\n".join(result_contexts)
            )

        if key:
            knowledge = metadata.setdefault(
                "knowledge",
                [],
            )

            if key not in knowledge:
                knowledge.append(key)

    # ==========================================================
    # Metadata Merge
    # ==========================================================

    @staticmethod
    def _merge_metadata(
        target: dict[str, Any],
        incoming: dict[str, Any],
    ) -> None:

        for key, value in incoming.items():

            if (
                key in target
                and isinstance(
                    target[key],
                    dict,
                )
                and isinstance(
                    value,
                    dict,
                )
            ):

                target[key].update(
                    value
                )

            elif (
                key in target
                and isinstance(
                    target[key],
                    list,
                )
                and isinstance(
                    value,
                    list,
                )
            ):

                target[key].extend(
                    item
                    for item in value
                    if item not in target[key]
                )

            else:

                target[key] = value

    # ==========================================================
    # Web Search
    # ==========================================================

    async def _search_web(
        self,
        question: str,
    ) -> dict[str, Any]:

        response = await self.web_search_service.search(
            query=question,
        )

        if not response.success:
            logger.warning(
                "Web search failed | query=%r | error=%s",
                question,
                response.error,
            )

            return {
                "context": "",
                "sources": [],
            }

        context: list[str] = []

        if response.answer:
            context.append(
                response.answer.strip()
            )

        sources: list[dict[str, Any]] = []

        for item in response.results:

            if item.content:
                context.append(
                    item.content.strip()
                )

            sources.append(
                {
                    "type": "web",
                    "knowledge_type": "web",
                    "title": item.title,
                    "url": item.url,
                    "score": item.score,
                }
            )

        return {
            "context": "\n\n".join(
                item
                for item in context
                if item
            ),
            "sources": sources,
        }

    async def _enrich_with_web(
        self,
        *,
        question: str,
        context: str,
        sources: list,
        metadata: dict[str, Any],
    ) -> tuple[str, list]:

        # ------------------------------------------------------
        # If explicit web_search=True, execute it directly.
        #
        # ContextEvaluator remains useful for future automatic
        # web enrichment when web search is not explicitly
        # requested.
        # ------------------------------------------------------

        evaluation = (
            await self.context_evaluator.evaluate(
                question=question,
                context=context,
                provider=metadata.get(
                    "provider"
                ),
                model=metadata.get(
                    "model"
                ),
            )
        )

        if not evaluation.needs_web_search:
            return context, sources

        result = await self._search_web(
            question
        )

        web_context = result.get(
            "context",
            "",
        )

        web_sources = result.get(
            "sources",
            [],
        )

        if web_context:

            context = self._merge_context(
                context,
                web_context,
            )

            metadata["web_used"] = True

        self._merge_sources(
            sources,
            web_sources,
        )

        return context, sources

    # ==========================================================
    # Generation
    # ==========================================================

    async def _generate_answer(
        self,
        *,
        question: str,
        history: list,
        context: str,
        sources: list,
        metadata: dict[str, Any],
        settings,
        web_search: bool,
    ) -> dict[str, Any]:

        return await self.graph.run(
            question=question,
            history=history,
            provider=settings.provider,
            model=settings.model,
            temperature=settings.temperature,
            max_tokens=settings.max_tokens,
            ai_enabled=settings.enabled,
            context=context,
            sources=sources,
            metadata=metadata,
            web_search=web_search,
        )

    # ==========================================================
    # Response
    # ==========================================================

    def _build_response(
        self,
        *,
        answer: str,
        sources: list,
        documents_found: bool,
        response_type: ResponseType,
        metadata: dict[str, Any],
    ) -> ChatResponse:

        normalized_sources = (
            self._normalize_sources(
                sources
            )
        )

        return ChatResponse(
            answer=answer or "",
            content=ResponseContent(
                title="AI Response",
                overview=answer or "",
            ),
            sources=normalized_sources,
            documents_found=documents_found,
            response_type=response_type,
            actions=[],
            metadata=metadata or {},
        )

    # ==========================================================
    # Source Normalization
    # ==========================================================

    def _normalize_sources(
        self,
        sources: list[Any] | None,
    ) -> list[SourceResponse]:
        """
        Normalize heterogeneous retrieval sources into the
        public SourceResponse schema.

        Retrieval systems may return IDs as integers, UUIDs,
        strings, or other scalar types. The API response contract
        exposes chunk_id as a string.
        """

        if not sources:
            return []

        normalized: list[SourceResponse] = []

        for source in sources:

            if source is None:
                continue

            # Pydantic model
            if hasattr(source, "model_dump"):
                source = source.model_dump()

            # Other mapping-like objects
            elif not isinstance(source, dict):
                try:
                    source = dict(source)
                except (TypeError, ValueError):
                    continue

            document_id = source.get("document_id")
            chunk_id = source.get("chunk_id")
            chunk_index = source.get("chunk_index")
            repository_id = source.get("repository_id")
            drive_file_id = source.get("drive_file_id")

            normalized.append(
                SourceResponse(
                    document_id=(
                        str(document_id)
                        if document_id is not None
                        else None
                    ),

                    chunk_id=(
                        str(chunk_id)
                        if chunk_id is not None
                        else None
                    ),

                    chunk_index=chunk_index,

                    filename=(
                        source.get("filename")
                        or source.get("title")
                    ),

                    title=source.get("title"),

                    knowledge_type=(
                        source.get("knowledge_type")
                        or source.get("type")
                        or "document"
                    ),

                    page_number=source.get(
                        "page_number"
                    ),

                    repository_id=(
                        str(repository_id)
                        if repository_id is not None
                        else None
                    ),

                    drive_file_id=(
                        str(drive_file_id)
                        if drive_file_id is not None
                        else None
                    ),

                    score=self._safe_float(
                        source.get("score")
                    ),

                    metadata=(
                        source.get("metadata")
                        if isinstance(
                            source.get("metadata"),
                            dict,
                        )
                        else {}
                    ),
                )
            )

        return normalized

    @staticmethod
    def _safe_float(value: Any) -> float:
        """
        Safely convert a retrieval score to float.
        """

        try:
            return float(value or 0.0)
        except (TypeError, ValueError):
            return 0.0

    # ==========================================================
    # Response Type
    # ==========================================================

    @staticmethod
    def _response_type(
        metadata: dict[str, Any],
    ) -> ResponseType:

        value = metadata.get(
            "response_type"
        )

        if value:

            try:

                return ResponseType(
                    str(value).lower()
                )

            except (
                ValueError,
                TypeError,
            ):
                pass

        if metadata.get(
            "documents_found"
        ):

            return ResponseType.DOCUMENT

        for source in (
            "repository",
            "image",
            "drive",
            "web",
        ):

            if metadata.get(
                f"{source}_used"
            ):

                try:

                    return ResponseType(
                        source
                    )

                except (
                    ValueError,
                    TypeError,
                ):

                    continue

        return ResponseType.GENERAL

    # ==========================================================
    # Repository Metadata
    # ==========================================================

    def _add_repository_metadata(
        self,
        *,
        metadata: dict[str, Any],
        repository_id: str | None,
    ) -> None:

        if not repository_id:
            return

        try:

            repository = (
                self.repository_service.get_repository(
                    repository_id
                )
            )

        except Exception:

            logger.exception(
                "Failed to load repository metadata."
            )

            return

        if not repository:
            return

        metadata["repository"] = {
            "id": str(
                repository.id
            ),
            "name": repository.name,
            "url": repository.source_url,
            "status": self._value(
                repository.status
            ),
            "source_type": self._value(
                repository.source_type
            ),
        }

        metadata["repository_used"] = True

    # ==========================================================
    # Usage
    # ==========================================================

    def _save_usage_safe(
        self,
        *,
        user_id: int,
        conversation_id: str,
        settings,
        usage: dict[str, Any],
        response_time_ms: int,
    ) -> None:

        if not usage:
            return

        try:

            prompt_tokens = int(
                usage.get(
                    "prompt_tokens",
                    0,
                )
                or 0
            )

            completion_tokens = int(
                usage.get(
                    "completion_tokens",
                    0,
                )
                or 0
            )

            total_tokens = int(
                usage.get(
                    "total_tokens",
                    0,
                )
                or 0
            )

            cost = (
                TokenCostCalculator.calculate(
                    provider=settings.provider,
                    model=settings.model,
                    prompt_tokens=prompt_tokens,
                    completion_tokens=completion_tokens,
                )
            )

            self.usage_repository.create(
                db=self.db,
                usage=AIUsage(
                    user_id=user_id,
                    conversation_id=conversation_id,
                    provider=settings.provider,
                    model=settings.model,
                    prompt_tokens=prompt_tokens,
                    completion_tokens=completion_tokens,
                    total_tokens=total_tokens,
                    estimated_cost=cost,
                    response_time_ms=response_time_ms,
                ),
            )

        except Exception:

            logger.exception(
                "Failed to save AI usage."
            )

    # ==========================================================
    # History
    # ==========================================================

    @staticmethod
    def _history_context(
        history: list,
    ) -> str:

        if not history:
            return ""

        lines: list[str] = []

        for message in history:

            if isinstance(
                message,
                dict,
            ):

                role = message.get(
                    "role",
                    "",
                )

                content = message.get(
                    "content",
                    "",
                )

            else:

                role = getattr(
                    message,
                    "role",
                    "",
                )

                content = getattr(
                    message,
                    "content",
                    "",
                )

            if content:

                lines.append(
                    f"{role}: {content}"
                )

        return "\n".join(
            lines
        )

    # ==========================================================
    # Generic Formatting
    # ==========================================================

    @staticmethod
    def _format_data(
        data: Any,
    ) -> str:

        if data is None:
            return ""

        if isinstance(
            data,
            bool,
        ):

            return str(data)

        if isinstance(
            data,
            (int, float),
        ):

            return str(data)

        if isinstance(
            data,
            str,
        ):

            return data.strip()

        if isinstance(
            data,
            dict,
        ):

            return "\n".join(
                f"{key}: {value}"
                for key, value in data.items()
                if value is not None
            )

        if isinstance(
            data,
            (list, tuple, set),
        ):

            return "\n".join(
                AIEngine._format_data(
                    item
                )
                for item in data
                if item is not None
            )

        return str(data)

    # ==========================================================
    # Context
    # ==========================================================

    @staticmethod
    def _join_context(
        context: Any,
    ) -> str:

        if not context:
            return ""

        if isinstance(
            context,
            str,
        ):

            return context.strip()

        if isinstance(
            context,
            (list, tuple),
        ):

            return "\n\n".join(
                str(item).strip()
                for item in context
                if item
            )

        return str(
            context
        ).strip()

    @staticmethod
    def _merge_context(
        current: str,
        additional: str,
    ) -> str:

        if current and additional:

            return (
                f"{current}\n\n"
                f"{additional}"
            )

        return (
            current
            or additional
        )

    # ==========================================================
    # Sources
    # ==========================================================

    @staticmethod
    def _unique_sources(
        sources: list,
    ) -> list:

        result: list = []
        seen: set[str] = set()

        for source in sources:

            if not isinstance(
                source,
                dict,
            ):

                result.append(
                    source
                )

                continue

            identity = (
                source.get("chunk_id")
                or source.get("document_id")
                or source.get("file_id")
                or source.get("id")
                or source.get("url")
                or source.get("path")
                or source.get("title")
                or repr(source)
            )

            identity = str(
                identity
            )

            if identity in seen:
                continue

            seen.add(
                identity
            )

            result.append(
                source
            )

        return result

    @staticmethod
    def _merge_sources(
        sources: list,
        new_sources: list,
    ) -> None:

        merged = AIEngine._unique_sources(
            sources + new_sources
        )

        sources.clear()
        sources.extend(
            merged
        )

    # ==========================================================
    # Helpers
    # ==========================================================

    @staticmethod
    def _value(
        value: Any,
    ) -> str:

        return str(
            getattr(
                value,
                "value",
                value,
            )
        )

    @staticmethod
    def _elapsed(
        started: float,
    ) -> int:

        return int(
            (
                time.perf_counter()
                - started
            )
            * 1000
        )

    @classmethod
    def _should_retry_retrieval(
        cls,
        *,
        intent: Any,
        context: str,
        sources: list,
        metadata: dict[str, Any],
    ) -> bool:
        """Return True when a knowledge request needs one retrieval retry."""
        intent_name = cls._value(
            getattr(intent, "intent", "")
        ).lower()

        operation = cls._value(
            getattr(intent, "operation", "")
        ).lower()

        intent_sources = {
            cls._value(source).lower()
            for source in (
                getattr(intent, "sources", None) or []
            )
        }

        # When a repository is explicitly attached to the chat,
        # repository retrieval is an explicit knowledge boundary.
        # Do not depend on intent classification for this decision.
        if metadata.get("repository_used"):
            text = (context or "").strip()

            if not text:
                return True

            if len(text) < 250:
                return True

            if metadata.get("repository_result_count", 0) == 0:
                return True

            return False

        knowledge_intents = {
            "knowledge",
            "search",
            "document",
            "repository",
            "retrieval",
        }

        knowledge_sources = {
            "file",
            "files",
            "document",
            "documents",
            "repository",
            "repo",
            "drive",
            "memory",
            "database",
            "knowledge",
        }

        if intent_name not in knowledge_intents and not (
            intent_sources & knowledge_sources
        ):
            return False

        # Never retry mutating operations.
        if operation in {
            "create",
            "update",
            "delete",
            "insert",
            "count",
        }:
            return False

        if metadata.get("web_used"):
            return False

        text = (context or "").strip()

        if not text:
            return True

        if len(text) < 250:
            return True

        if metadata.get("result_count") == 0:
            return True

        if metadata.get("documents_found") is False:
            return True

        return False

    @staticmethod
    def _is_better_retrieval_result(
        *,
        current_context: str,
        current_sources: list,
        retry_context: str,
        retry_sources: list,
    ) -> bool:
        """Choose the retry result only when it adds meaningful evidence."""
        current_length = len(
            (current_context or "").strip()
        )
        retry_length = len(
            (retry_context or "").strip()
        )

        current_count = len(
            current_sources or []
        )
        retry_count = len(
            retry_sources or []
        )

        if not retry_context and not retry_sources:
            return False

        if not current_context and retry_context:
            return True

        if retry_count > current_count:
            return True

        if retry_length >= max(
            current_length + 200,
            int(current_length * 1.25),
        ):
            return True

        return False

    async def _rewrite_for_retrieval(
        self,
        *,
        query: str,
        context: str = "",
    ) -> str:
        query = (query or "").strip()

        if not query:
            return query

        try:
            rewritten = await self.query_rewriter.rewrite(
                query,
                context=context,
            )
        except Exception:
            logger.exception(
                "Query rewriting failed; using original query."
            )
            return query

        rewritten = str(
            rewritten or ""
        ).strip()

        if not rewritten:
            return query

        if rewritten == query:
            return query

        logger.info(
            "Query rewritten for retrieval | original=%s | rewritten=%s",
            query,
            rewritten,
        )

        return rewritten
    
    
    

ai_engine = AIEngine