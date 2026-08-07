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
from src.ai.pricing.token_cost_calculator import TokenCostCalculator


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


from src.ai.embeddings.embedding_service import (
    EmbeddingService,
)

from src.ai.vectorstores.qdrant_service import (
    QdrantService,
)

from src.modules.chat.services.intent_detector import (
    intent_detector,
)

from src.modules.databases.services.database_response_builder import (
    database_response_builder,
)


from src.ai.retrieval.retrieval_service import (
    RetrievalService,
)

from src.modules.repositories.services.repository_service import (
    RepositoryService,
)

from src.ai.router.knowledge_router import KnowledgeRouter
from src.modules.workspace.services.workspace_service import WorkspaceService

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

    _web_search_service = WebSearchService()
    _context_evaluator = ContextEvaluator()
    

    def __init__(self, db: Session):

        self.db = db

        self.graph = self._graph

        self.settings_service = AISettingsService()
        self.usage_repository = AIUsageRepository()

        self.web_search_service = self._web_search_service

        self.context_evaluator = self._context_evaluator

        self.embedding_service = EmbeddingService()

        self.qdrant_service = QdrantService()

        self.retrieval_service = RetrievalService(
            db=self.db,
        )

        self.repository_service = RepositoryService(
            db=self.db,
        )

        # ==========================================
        # Workspace
        # ==========================================

        self.workspace_service = WorkspaceService(
            retrieval_service=self.retrieval_service,
            repository_service=self.repository_service,
            database_service=self.database_service,
            google_drive_service=self.google_drive_service,
            memory_service=self.memory_service,
        )

        # ==========================================
        # Knowledge Router
        # ==========================================

        self.knowledge_router = KnowledgeRouter(
            retrieval_service=self.retrieval_service,
            repository_service=self.repository_service,
            web_search_service=self.web_search_service,
            workspace_service=self.workspace_service,
        )

    async def execute(
        self,
        *,
        user_id: int,
        conversation_id: str,
        question: str,
        history: list,
        document_ids: Optional[list[int]] = None,
        repository_id: str | None = None,
        web_search: bool = False,
    ) -> ChatResponse:

        try:
            # --------------------------------------------------
            # Load AI Settings
            # --------------------------------------------------

            settings = self.settings_service.get_or_create_settings(
                db=self.db,
                user_id=user_id,
            )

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

            intent_result = intent_detector.detect(
                question,
            )

            intent = intent_result.intent

            # ==========================================
            # Route enterprise knowledge
            # ==========================================

            route = self.knowledge_router.route(
                question=question,
                intent=intent_result,
                user_id=user_id,
            )

            # ==========================================
            # Routed enterprise knowledge
            # ==========================================

            workspace = route.get("workspace")

            documents = route.get("documents")

            repository = route.get("repository")

            database = route.get("database")

            google_drive = route.get("google_drive")

            ocr = route.get("ocr")

            web = route.get("web")

            memory = route.get("memory")

            logger.info("Knowledge Route: %s", route.keys())

            logger.info(
                "Detected intent: %s (%.2f)",
                intent.value,
                intent_result.confidence,
            )

            workspace = route.get("workspace")

            if workspace is not None:

                return self._build_chat_response(
                    answer=workspace,
                    sources=[],
                    documents_found=False,
                    response_type=ResponseType.GENERAL,
                    actions=[],
                    metadata={
                        "answer_source": "workspace",
                    },
                )

            documents = route.get("documents")

            if documents is not None:

                retrieved = documents

            else:

                # ==================================================
                # Workspace
                # ==================================================

                if workspace is not None:

                    return self._build_chat_response(
                        answer=workspace,
                        sources=[],
                        documents_found=False,
                        response_type=ResponseType.GENERAL,
                        actions=[],
                        metadata={
                            "answer_source": "workspace",
                        },
                    )

                # ==================================================
                # Documents
                # ==================================================

                if documents is not None:

                    retrieved = documents

                else:

                    retrieved = await self.retrieval_service.retrieve(
                        question=question,
                        intent=intent_result,
                        user_id=user_id,
                        conversation_id=conversation_id,
                    )

                # ==================================================
                # Repository (Future)
                # ==================================================

                if repository is not None:
                    logger.info("Repository context available.")

                # ==================================================
                # Database (Future)
                # ==================================================

                if database is not None:
                    logger.info("Database context available.")

                # ==================================================
                # Google Drive (Future)
                # ==================================================

                if google_drive is not None:
                    logger.info("Google Drive context available.")

                # ==================================================
                # OCR / Images (Future)
                # ==================================================

                if ocr is not None:
                    logger.info("OCR context available.")

                # ==================================================
                # Web (Future)
                # ==================================================

                if web is not None:
                    logger.info("Web context available.")

                # ==================================================
                # Memory (Future)
                # ==================================================

                if memory is not None:
                    logger.info("Memory context available.")

            retrieval_metadata = retrieved.metadata

            context = "\n\n".join(retrieved.context)

            sources = retrieved.sources

            documents_found = bool(retrieved.context)

            metadata = {
                "answer_source": "general",
                "knowledge_type": "general",
                "documents_found": documents_found,
                "repository_used": False,
                "image_used": False,
                "drive_used": False,
                "web_used": False,
            }

            metadata.update(retrieval_metadata)

            if sources:

                knowledge_types = {
                    source.get("knowledge_type", "document")
                    for source in sources
                }

                metadata["repository_used"] = "repository" in knowledge_types

                metadata["image_used"] = "image" in knowledge_types

                metadata["drive_used"] = "drive" in knowledge_types

                metadata["web_used"] = "web" in knowledge_types

                if metadata["repository_used"]:
                    metadata["answer_source"] = "repository"

                elif metadata["image_used"]:
                    metadata["answer_source"] = "image"

                elif metadata["drive_used"]:
                    metadata["answer_source"] = "drive"

                elif metadata["web_used"]:
                    metadata["answer_source"] = "web"

                elif documents_found:
                    metadata["answer_source"] = "document"


            # ------------------------------------------
            # MOVE THIS HERE (outside if sources)
            # ------------------------------------------

            if repository_id:

                repository = self.repository_service.get_repository(
                    repository_id,
                )

                if repository:

                    metadata["repository"] = {
                        "id": str(repository.id),
                        "name": repository.name,
                        "url": repository.source_url,
                        "status": (
                            repository.status.value
                            if hasattr(repository.status, "value")
                            else str(repository.status)
                        ),
                        "source_type": (
                            repository.source_type.value
                            if hasattr(repository.source_type, "value")
                            else str(repository.source_type)
                        ),
                    }

                    metadata["repository_used"] = True

            response_type = self._determine_response_type(metadata)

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

                    logger.info("Context insufficient. Performing web search.")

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
                        source.get("url") for source in sources if source.get("url")
                    }

                    for source in web_sources:

                        if source.get("url") not in existing_urls:

                            sources.append(source)
                            metadata["web_used"] = True

                            if metadata["answer_source"] == "general":
                                metadata["answer_source"] = "web"

            # ==================================================
            # Response Flow
            # ==================================================

            if documents_found:

                # ------------------------------------------
                # AI Disabled
                # ------------------------------------------

                if not settings.enabled:

                    result = self._build_chat_response(
                        answer=context,
                        sources=sources,
                        documents_found=True,
                        response_type=response_type,
                        actions=["search_web"],
                        metadata=metadata,
                    )

                    usage = {}

                # ------------------------------------------
                # AI Enabled
                # ------------------------------------------

                else:

                    logger.info(
                        "Generating AI response using %s (%s).",
                        settings.provider,
                        settings.model,
                    )

                    generation_started = time.perf_counter()

                    raw_result = await self._generate_answer(
                        question=question,
                        history=history,
                        context=context,
                        sources=sources,
                        settings=settings,
                        web_search=False,
                    )

                    logger.info(
                        "AI generation completed in %.2f ms",
                        (time.perf_counter() - generation_started) * 1000,
                    )

                    usage = raw_result.get("usage", {})

                    result = self._build_chat_response(
                        answer=raw_result["answer"],
                        sources=raw_result["sources"],
                        documents_found=True,
                        response_type=response_type,
                        actions=["search_web"],
                        metadata=metadata,
                    )

            # --------------------------------------------------
            # No Enterprise Knowledge Found
            # --------------------------------------------------

            else:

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

                    metadata["web_used"] = True

                    response_type = self._determine_response_type(metadata)

                    result = self._build_chat_response(
                        answer=raw_result["answer"],
                        sources=raw_result["sources"],
                        documents_found=False,
                        response_type=response_type,
                        actions=["search_web"],
                        metadata=metadata,
                    )

                elif settings.enabled:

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
                        sources=raw_result["sources"],
                        documents_found=False,
                        response_type=ResponseType.GENERAL,
                        actions=["search_web"],
                        metadata=metadata,
                    )

                else:

                    usage = {}

                    result = self._build_chat_response(
                        answer="No relevant knowledge was found.",
                        sources=[],
                        documents_found=False,
                        response_type=ResponseType.GENERAL,
                        actions=["search_web"],
                        metadata=metadata,
                    )

            # --------------------------------------------------
            # Save Usage
            # --------------------------------------------------
            elapsed_ms = int((time.perf_counter() - started) * 1000)
            self._save_usage(
                user_id=user_id,
                conversation_id=conversation_id,
                settings=settings,
                usage=usage,
                response_time_ms=elapsed_ms,
            )

            result.documents_found = documents_found

            return result
        
        except Exception as e:
            logger.exception("AI Engine execute faild")
            raise

    async def stream(
        self,
        *,
        user_id: int,
        conversation_id: str,
        question: str,
        history: list,
        document_ids: list[int] | None = None,
        repository_id: str | None = None,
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
            repository_id=repository_id,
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
                **result.metadata,
                "documents_found": result.documents_found,
                "response_type": result.response_type.value,
                "actions": result.actions,
                "sources_count": len(result.sources),
            },
        }

        logger.debug("Metadata streaming completed.")

        yield {
            "type": "done",
            "content": None,
        }

        logger.debug("Streaming completed.")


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
                    "knowledge_type": "web",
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


    def _build_chat_response(
        self,
        *,
        answer: str,
        sources: list,
        documents_found: bool,
        response_type: ResponseType,
        actions: list[str],
        metadata: dict | None = None,
    ) -> ChatResponse:
        """
        Build a standardized chat response.
        """

        response = ChatResponse(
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

        # Only set metadata if ChatResponse supports it.
        if metadata is not None and hasattr(response, "metadata"):
            response.metadata = metadata

        return response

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
            logger.exception("Failed to save AI usage.")

    def _determine_response_type(
        self,
        metadata: dict,
    ) -> ResponseType:

        if metadata.get("database_used"):
            return ResponseType.DATABASE

        if metadata.get("repository_used"):
            return ResponseType.REPOSITORY

        if metadata.get("image_used"):
            return ResponseType.IMAGE

        if metadata.get("drive_used"):
            return ResponseType.DRIVE

        if metadata.get("web_used"):
            return ResponseType.WEB

        if metadata.get("documents_found"):
            return ResponseType.DOCUMENT

        return ResponseType.GENERAL
