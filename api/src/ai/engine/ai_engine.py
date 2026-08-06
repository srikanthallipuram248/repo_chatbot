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

from src.modules.chat.services.intent_detector import (
    intent_detector,
)

from src.modules.chat.constants.chat_intents import (
    ChatIntent,
)

from src.modules.databases.services.database_service import (
    DatabaseService,
)

from src.modules.databases.services.database_response_builder import (
    database_response_builder,
)

from src.ai.retrieval.context_builder import (
    ContextBuilder,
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

    _search_tool = DocumentSearchTool()
    
    _search_tool = DocumentSearchTool()    
    _graph = ChatGraph()

    _search_tool = DocumentSearchTool()
    _image_search_tool = DocumentSearchTool()

    _web_search_service = WebSearchService()
    _context_evaluator = ContextEvaluator()
    _repository_detector = RepositoryIntentDetector()
    _context_builder = ContextBuilder()


    def __init__(self, db: Session):

        self.db = db

        self.graph = self._graph

        self.search_tool = self._search_tool
        
        self.image_search_tool = self._image_search_tool

        self.settings_service = AISettingsService()
        self.usage_repository = AIUsageRepository()
        
        self.web_search_service = self._web_search_service

        self.context_evaluator = self._context_evaluator

        self.embedding_service = EmbeddingService()

        self.qdrant_service = QdrantService()

        self.database_service = DatabaseService()

        self.context_builder = self._context_builder
        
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
        repository_id: str | None = None,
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
            conversation_id=conversation_id,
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
        # intent = self._detect_intent(
        #     question=question,
        #     repository_id=repository_id,
        #     document_ids=document_ids,
        # )
        intent_result = intent_detector.detect(
            question,
        )

        intent = intent_result.intent

        logger.info(
            "Detected intent: %s (%.2f)",
            intent.value,
            intent_result.confidence,
        )
        
        search_result = await self._retrieve_context(
            user_id=user_id,
            question=question,
            intent=intent,
            document_ids=document_ids,
            repository_id=repository_id,
        )

        retrieval_metadata = search_result.get(
            "metadata",
            {},
        )

        database_result = search_result.get("database_result")

        if database_result is not None:

            logger.info(
                "Returning database response."
            )

            return database_response_builder.build(
        database_result,
    )

        documents = search_result.get("documents", [])
        context = search_result.get("context", "")
        sources = search_result.get("sources", [])

        documents_found = search_result.get(
            "documents_found",
            bool(documents),
        )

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

            metadata["repository_used"] = (
                "repository" in knowledge_types
            )

            metadata["image_used"] = (
                "image" in knowledge_types
            )

            metadata["drive_used"] = (
                "drive" in knowledge_types
            )

            metadata["web_used"] = (
                "web" in knowledge_types
            )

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
        
        response_type = self._determine_response_type(
            metadata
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

                response_type = self._determine_response_type(
                    metadata
                )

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
        elapsed_ms = int(
            (time.perf_counter() - started) * 1000
        )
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
            knowledge_type="document",
        )

    
    async def _search_images(
        self,
        *,
        question: str,
        document_ids: Optional[list[int]] = None,
    ) -> dict:

        return await self.image_search_tool.execute(
            query=question,
            document_ids=document_ids,
            knowledge_type="image",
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
        if (
            metadata is not None
            and hasattr(response, "metadata")
        ):
            response.metadata = metadata

        return response


    # ===========================
    # Helper
    # ===========================
    async def _process_repository_request(
        self,
        *,
        conversation_id: str,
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
                conversation_id=conversation_id,
            )

            logger.info("RepositoryRequest = %s", request)

            repository = self.repository_service.create_repository(
                request,
            )

            self.repository_processing_service.process(
                repository,
            )

            metadata = {
                "answer_source": "repository",
                "knowledge_type": "repository",
                "documents_found": True,
                "repository_used": True,
                "image_used": False,
                "drive_used": False,
                "web_used": False,

                "repository": {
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
                },
            }

            return self._build_chat_response(
                answer=(
                    "Repository indexed successfully.\n\n"
                    "You can now ask questions about this repository directly."
                ),
                sources=[],
                documents_found=True,
                response_type=ResponseType.REPOSITORY,
                actions=["view_dashboard"],
                metadata=metadata,
            )

    async def _retrieve_context(
        self,
        *,
        user_id: int,
        question: str,
        intent: ChatIntent,
        repository_id: str | None,
        document_ids: list[int] | None,
    ):
        search_started = time.perf_counter()

        document_result = {
            "context": "",
            "sources": [],
            "documents": [],
        }

        image_result = {
            "context": "",
            "sources": [],
            "documents": [],
        }

        repository_result = {
            "context": "",
            "sources": [],
            "documents": [],
        }

        database_result = None

        logger.info(
            "Knowledge retrieval started | intent=%s",
            intent.value,
        )

        # ==================================================
        # DATABASE
        # ==================================================

        if intent == ChatIntent.DATABASE:

            logger.info("Executing database query...")

            database_result = self.database_service.query(
                connection_id="default",
                question=question,
            )

            return {
                "database_result": database_result,
                "documents": [],
                "context": "",
                "sources": [],
                "documents_found": True,
                "metadata": {
                    "database_used": True,
                    "answer_source": "database",
                },
            }

        # ==================================================
        # REPOSITORY
        # ==================================================

        elif intent == ChatIntent.REPOSITORY:

            logger.info("Searching repository...")

            repository_result = await self.search_tool.execute(
                query=question,
                repository_id=repository_id,
                knowledge_type="repository",
            )

        # ==================================================
        # IMAGE
        # ==================================================

        elif intent == ChatIntent.IMAGE:

            logger.info(
                "Searching image knowledge..."
            )

            image_result = await self._search_images(
                question=question,
                document_ids=document_ids,
            )

        # ==================================================
        # DOCUMENT
        # ==================================================

        elif intent == ChatIntent.DOCUMENT:

            logger.info(
                "Searching documents and images..."
            )

            document_result = await self._search_documents(
                question=question,
                document_ids=document_ids,
            )

            image_result = await self._search_images(
                question=question,
                document_ids=document_ids,
            )

        # ==================================================
        # GENERAL
        # ==================================================

        else:

            logger.info(
                "General question detected. Searching all enterprise knowledge..."
            )

            document_result = await self._search_documents(
                question=question,
                document_ids=document_ids,
            )

            image_result = await self._search_images(
                question=question,
                document_ids=document_ids,
            )
        # ==================================================
        # Merge Documents
        # ==================================================

        merged_documents = []

        seen_documents = set()

        for item in (
            repository_result.get("documents", [])
            + document_result.get("documents", [])
            + image_result.get("documents", [])
        ):

            key = (
                item.get("knowledge_type"),
                item.get("document_id"),
                item.get("repository_id"),
                item.get("chunk_id"),
            )

            if key in seen_documents:
                continue

            seen_documents.add(key)

            merged_documents.append(item)
        
        
        # ==================================================
        # Sort by Relevance
        # ==================================================

        merged_documents.sort(
            key=lambda item: (
                item.get("reranker_score")
                or item.get("hybrid_score")
                or item.get("vector_score")
                or 0.0
            ),
            reverse=True,
        )
        
        # ==================================================
        # Merge Context
        # ==================================================
        
        context_result = self.context_builder.build(
            merged_documents,
            )
        
        merged_context = context_result["context"]
        merged_sources = context_result["sources"]

        # ==================================================
        # Logging
        # ==================================================

        elapsed_ms = (
            time.perf_counter() - search_started
        ) * 1000

        logger.info(
            "Knowledge retrieval completed | "
            "repository=%d document=%d image=%d total=%d "
            "time=%.2f ms",
            len(repository_result.get("documents", [])),
            len(document_result.get("documents", [])),
            len(image_result.get("documents", [])),
            len(merged_documents),
            elapsed_ms,
        )

        # ==================================================
        # Return
        # ==================================================

        return {
            "database_result": database_result,
            "documents": merged_documents,
            "context": merged_context,
            "sources": merged_sources,
            "documents_found": bool(merged_documents),
        }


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
    
    
    
    # def _detect_intent(
    #     self,
    #     *,
    #     question: str,
    #     repository_id: str | None,
    #     document_ids: list[int] | None,
    # ) -> str:

    #     question = question.lower()

    #     image_keywords = [
    #         "image",
    #         "picture",
    #         "photo",
    #         "diagram",
    #         "figure",
    #         "logo",
    #         "screenshot",
    #     ]

    #     repository_keywords = [
    #         "repository",
    #         "repo",
    #         "github",
    #         "gitlab",
    #         "project",
    #         "architecture",
    #         "structure",
    #         "folder",
    #         "directory",
    #         "package",
    #         "module",
    #         "service",
    #         "controller",
    #         "router",
    #         "endpoint",
    #         "model",
    #         "schema",
    #         "entity",
    #         "database",
    #         "migration",
    #         "class",
    #         "function",
    #         "method",
    #         "api",
    #         "source code",
    #         "implementation",
    #         "code",
    #     ]

    #     if (
    #         repository_id
    #         and any(
    #             word in question
    #             for word in repository_keywords
    #         )
    #     ):
    #         return "repository"

    #     if any(word in question for word in repository_keywords):
    #         return "repository"

    #     if any(word in question for word in image_keywords):
    #         return "image"

    #     if document_ids:
    #         return "document"

    #     return "general"
    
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

    