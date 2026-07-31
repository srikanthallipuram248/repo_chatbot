"""
Enterprise AI Engine

Central entry point for all AI execution.
"""

import time
from typing import Optional

from sqlalchemy.orm import Session

from src.ai.langgraph.graph import ChatGraph
from src.modules.ai_mode.models.ai_usage_model import AIUsage
from src.modules.ai_mode.repositories.ai_usage_repository import (
    AIUsageRepository,
)
from src.modules.ai_mode.services.ai_settings_service import (
    AISettingsService,
)
from src.ai.pricing.token_cost_calculator import (
    TokenCostCalculator
)

from src.ai.tools.document_search_tool import (
    DocumentSearchTool,
)

from src.modules.web_search.schemas.web_search_request import (
    WebSearchRequest,
)
from src.modules.web_search.services.web_search_service import (
    WebSearchService,
)
from src.ai.evaluation.context_evaluator import (
    ContextEvaluator,
)

from src.modules.chat.schemas.responses.chat_response import (
    ChatResponse,
    ResponseContent,
)

from src.modules.chat.schemas.responses.response_types import (
    ResponseType,
)

from src.modules.repositories.services.repository_intent_detector import (
    RepositoryIntentDetector,
)

from src.modules.repositories.services.repository_service import (
    RepositoryService,
)

from src.modules.repositories.processing.repository_processing_service import (
    RepositoryProcessingService
)

from src.ai.embeddings.embedding_service import (
    EmbeddingService,
)

from src.ai.vectorstores.qdrant_service import (
    QdrantService,
)

from src.modules.repositories.schemas.repository_request import (
    RepositoryRequest,
)


from src.core.logging import get_logger

logger = get_logger(__name__)


class AIEngine:
    """
    Central AI execution engine.

    Responsibilities
    ----------------
    - Load AI settings
    - Search uploaded documents
    - Decide response flow
    - Generate AI responses
    - Persist AI usage
    """

    _graph = ChatGraph()

    _search_tool = DocumentSearchTool()

    _web_search_service = WebSearchService()

    _context_evaluator = ContextEvaluator()

    _repository_detector = RepositoryIntentDetector()


    def __init__(self, db: Session):

        self.db = db

        self.graph = self._graph

        self.search_tool = self._search_tool

        self.settings_service = AISettingsService()
        self.usage_repository = AIUsageRepository()
        
        self.web_search_service = self._web_search_service

        self.context_evaluator = self._context_evaluator

        self.embedding_service = EmbeddingService()

        self.qdrant_service = QdrantService()

        self.repository_detector = self._repository_detector

        self.repository_service = RepositoryService(
            db=self.db
        )

        self.repository_processing_service = (
            RepositoryProcessingService(
                db=self.db,
                embedding_service=self.embedding_service,
                qdrant_service=self.qdrant_service,
            )
        )

    async def execute(
        self,
        *,
        user_id: int,
        conversation_id: str,
        question: str,
        history: list,
        document_ids: Optional[list[int]] = None,
        web_search: bool = False,
    ) -> ChatResponse:

        # --------------------------------------------------
        # Load AI Settings
        # --------------------------------------------------

        settings = self.settings_service.get_or_create_settings(
            db=self.db,
            user_id=user_id,
        )

        repository_result = await self._process_repository_request(
            question=question,
        )

        if repository_result:
            return repository_result
        
        logger.info(
            "AI Settings | enabled=%s provider=%s model=%s",
            settings.enabled,
            settings.provider,
            settings.model,
        )

        started = time.perf_counter()
        usage = {}

        # --------------------------------------------------
        # Search Uploaded Documents
        # --------------------------------------------------
        search_result = await self._retrieve_context(
            question=question,
            document_ids=document_ids,
        )

        documents = search_result.get("documents", [])
        context = search_result.get("context", "")
        sources = search_result.get("sources", [])

        documents_found = search_result.get(
            "documents_found",
            bool(documents),
        )
        
        # --------------------------------------------------
        # Evaluate Context
        # --------------------------------------------------

        if web_search:

            evaluation = await self.context_evaluator.evaluate(
                question=question,
                context=context,
                provider=settings.provider,
                model=settings.model,
            )

            if evaluation.needs_web_search:

                logger.info(
                    "Context insufficient. Performing web search."
                )

                web_result = await self._search_web(
                    question=question,
                )

                web_context = web_result.get("context", "")
                web_sources = web_result.get("sources", [])

                if web_context:

                    if context:
                        context = f"""
                            ========== UPLOADED DOCUMENTS ==========
                            {context}

                            ========== WEB INFORMATION ==========
                            {web_context}
                            """.strip()
                    else:
                        context = web_context

                existing_urls = {
                    source.get("url")
                    for source in sources
                    if source.get("url")
                }

                for source in web_sources:

                    if source.get("url") not in existing_urls:

                        sources.append(source)

            # # --------------------------------------------------
            # # Final Context Status
            # # --------------------------------------------------

            # documents_found = bool(context.strip())

        # ==================================================
        # Response Flow
        # ==================================================

        if documents_found:

            # AI OFF
            if not settings.enabled:

                result = self._build_chat_response(
                    answer=context,
                    sources=sources,
                    documents_found=True,
                    response_type=ResponseType.DOCUMENT,
                    actions=["search_web"],
                )

                usage = {}

            # AI ON
            else:

                logger.info(
                    "Generating AI response using %s (%s).",
                    settings.provider,
                    settings.model,
                )

                generation_started = time.perf_counter()

                try:

                    raw_result = await self._generate_answer(
                        question=question,
                        history=history,
                        context=context,
                        sources=sources,
                        settings=settings,
                        web_search=False,
                    )

                except Exception:

                    logger.exception(
                        "Failed to generate AI response."
                    )

                    raise

                logger.info(
                    "AI generation completed in %.2f ms",
                    (time.perf_counter() - generation_started) * 1000,
                )

                usage = raw_result.get("usage", {})

                result = self._build_chat_response(
                    answer=raw_result["answer"],
                    sources=raw_result["sources"],
                    documents_found=True,
                    response_type=ResponseType.DOCUMENT,
                    actions=["search_web"],
                )

        else:

            # Nothing found in uploaded documents

            if web_search:

                raw_result = await self._generate_answer(
                    question=question,
                    history=history,
                    context="",
                    sources=[],
                    settings=settings,
                    web_search=True,
                )

                usage = raw_result.get("usage", {})

                result = self._build_chat_response(
                    answer=raw_result["answer"],
                    sources=raw_result["sources"],
                    documents_found=False,
                    response_type=ResponseType.WEB,
                    actions=[],
                )

            else:

                # --------------------------------------------------
                # No uploaded documents found
                # --------------------------------------------------

                if settings.enabled:

                    logger.info(
                        "No uploaded documents found. Falling back to external AI."
                    )

                    raw_result = await self._generate_answer(
                        question=question,
                        history=history,
                        context="",
                        sources=[],
                        settings=settings,
                        web_search=False,
                    )

                    usage = raw_result.get("usage", {})

                    result = self._build_chat_response(
                        answer=raw_result["answer"],
                        sources=[],
                        documents_found=False,
                        response_type=ResponseType.GENERAL,
                        actions=[],
                    )

                else:

                    usage = {}

                    result = self._build_chat_response(
                        answer="There is no information available in the uploaded documents.",
                        sources=[],
                        documents_found=False,
                        response_type=ResponseType.ERROR,
                        actions=["search_web"],
                    )

        elapsed_ms = int(
            (time.perf_counter() - started) * 1000
        )

        logger.info(
            "AI request completed in %d ms",
            elapsed_ms,
        )

        # --------------------------------------------------
        # Save Usage
        # --------------------------------------------------

        self._save_usage(
            user_id=user_id,
            conversation_id=conversation_id,
            settings=settings,
            usage=usage,
            response_time_ms=elapsed_ms,
        )

        result.documents_found = documents_found

        return result


    async def stream(
        self,
        *,
        user_id: int,
        conversation_id: str,
        question: str,
        history: list,
        document_ids: list[int] | None = None,
        web_search: bool = False,
    ):

        logger.info("AIEngine stream started.")
        logger.debug("Streaming response started.")

        result = await self.execute(
            user_id=user_id,
            conversation_id=conversation_id,
            question=question,
            history=history,
            document_ids=document_ids,
            web_search=web_search,
        )

        logger.info("AIEngine execution completed.")

        yield {
            "type": "token",
            "content": result.answer,
        }

        logger.debug("Token sent.")

        yield {
            "type": "sources",
            "content": result.sources,
        }

        logger.debug("Sources sent.")

        logger.debug("Metadata sent.")

        yield {
            "type": "metadata",
            "content": {
                "documents_found": result.documents_found,
                "response_type": result.response_type.value,
                "actions": result.actions,
            },
        }

        logger.debug("Metadata streaming completed.")

        yield {
            "type": "done",
            "content": None,
        }

        logger.debug("Streaming completed.")
    # ==================================================
    # Document Retrieval
    # ==================================================

    async def _search_documents(
        self,
        *,
        question: str,
        document_ids: Optional[list[int]] = None,
    ) -> dict:
        """
        Search uploaded documents.
        """

        return await self.search_tool.execute(
            query=question,
            document_ids=document_ids,
        )

    # ==================================================
    # Web Search
    # ==================================================
    async def _search_web(
        self,
        *,
        question: str,
    ) -> dict:
        """
        Search trusted web sources and return the same structure
        as DocumentSearchTool.
        """

        response = await self.web_search_service.search(
            WebSearchRequest(
                query=question,
            )
        )

        if not response.success:
            return {
                "context": "",
                "sources": [],
                "documents": [],
                "retrieved_count": 0,
                "returned_count": 0,
            }

        context_parts = []

        if response.answer:
            context_parts.append(response.answer)

        sources = []

        for result in response.results:

            context_parts.append(result.content)

            sources.append(
                {
                    "type": "web",
                    "title": result.title,
                    "url": result.url,
                }
            )

        return {
            "context": "\n\n".join(context_parts),
            "sources": sources,
            "documents": response.results,
            "retrieved_count": len(response.results),
            "returned_count": len(response.results),
        }


    # ==================================================
    # AI Generation
    # ==================================================

    async def _generate_answer(
        self,
        *,
        question: str,
        history: list,
        context: str,
        sources: list,
        settings,
        web_search: bool = False,
    ) -> dict:
        """
        Generate an AI response using the prepared context.
        """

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
            web_search=web_search,
        )

    # def _get_validated_settings(
    #     self,
    #     *,
    #     user_id: int,
    # ):
    #     """
    #     Load AI settings and validate AI mode and token limits.
    #     """

    #     settings = self.settings_service.get_or_create_settings(
    #         db=self.db,
    #         user_id=user_id,
    #     )

    #     logger.info(
    #         "Validated AI Settings | enabled=%s provider=%s model=%s",
    #         settings.enabled,
    #         settings.provider,
    #         settings.model,
    #     )

    #     if not settings.enabled:
    #         raise ValueError("AI Mode is disabled.")

    #     daily_remaining = (
    #         self.settings_service.get_remaining_daily_tokens(
    #             self.db,
    #             user_id,
    #         )
    #     )

    #     if daily_remaining <= 0:
    #         raise ValueError(
    #             "Daily token limit exceeded."
    #         )

    #     monthly_remaining = (
    #         self.settings_service.get_remaining_monthly_tokens(
    #             self.db,
    #             user_id,
    #         )
    #     )

    #     if monthly_remaining <= 0:
    #         raise ValueError(
    #             "Monthly token limit exceeded."
    #         )

    #     return settings


    def _build_chat_response(
        self,
        *,
        answer: str,
        sources: list,
        documents_found: bool,
        response_type: ResponseType,
        actions: list[str],
    ) -> ChatResponse:

        return ChatResponse(
            answer=answer,
            content=ResponseContent(
                title="AI Response",
                overview=answer,
            ),
            sources=sources,
            documents_found=documents_found,
            response_type=response_type,
            actions=actions,
        )



    # ===========================
    # Helper
    # ===========================
    async def _process_repository_request(
        self,
        *,
        question: str,
    ) -> ChatResponse | None:

        repository_url = (
            self.repository_detector.extract_repository_url(
                question
            )
        )

        if repository_url:

            logger.info(
                "Repository URL detected: %s",
                repository_url,
            )

            logger.info("=== NEW AI_ENGINE CODE ===")
            logger.info("Repository URL: %s", repository_url)

            request = RepositoryRequest(
                source_url=repository_url,
            )

            logger.info("RepositoryRequest = %s", request)

            repository = self.repository_service.create_repository(
                request,
            )

            self.repository_processing_service.process(
                repository,
            )

            return self._build_chat_response(
                answer=(
                    "Repository indexed successfully. "
                    "You can now ask questions about it."
                ),
                sources=[],
                documents_found=True,
                response_type=ResponseType.DOCUMENT,
                actions=[],
            )

    async def _retrieve_context(
        self,
        *,
        question: str,
        document_ids: Optional[list[int]] = None,
    ) -> dict:
        """
        Search uploaded documents and log retrieval statistics.
        """

        search_started = time.perf_counter()

        search_result = await self._search_documents(
            question=question,
            document_ids=document_ids,
        )

        search_time_ms = (
            time.perf_counter() - search_started
        ) * 1000

        documents = search_result.get("documents", [])
        context = search_result.get("context", "")
        sources = search_result.get("sources", [])

        documents_found = search_result.get(
            "documents_found",
            bool(documents),
        )

        logger.info(
            (
                "Document search completed | "
                "documents=%d "
                "context_length=%d "
                "sources=%d "
                "documents_found=%s "
                "time=%.2f ms"
            ),
            len(documents),
            len(context),
            len(sources),
            documents_found,
            search_time_ms,
        )

        return search_result


    def _save_usage(
        self,
        *,
        user_id: int,
        conversation_id: str,
        settings,
        usage: dict,
        response_time_ms: int,
    ) -> None:
        """
        Persist AI usage statistics.
        """

        if not usage:
            return

        try:

            self.usage_repository.create(
                db=self.db,
                usage=AIUsage(
                    user_id=user_id,
                    conversation_id=conversation_id,
                    provider=settings.provider,
                    model=settings.model,
                    prompt_tokens=usage.get("prompt_tokens", 0),
                    completion_tokens=usage.get("completion_tokens", 0),
                    total_tokens=usage.get("total_tokens", 0),
                    estimated_cost=TokenCostCalculator.calculate(
                        provider=settings.provider,
                        model=settings.model,
                        prompt_tokens=usage.get("prompt_tokens", 0),
                        completion_tokens=usage.get("completion_tokens", 0),
                    ),
                    response_time_ms=response_time_ms,
                ),
            )

        except Exception:
            logger.exception(
                "Failed to save AI usage."
            )

    