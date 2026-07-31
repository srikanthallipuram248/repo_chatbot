from __future__ import annotations

from uuid import UUID

from src.ai.rerankers.cross_encoder_reranker import (
    CrossEncoderReranker,
)
from src.ai.retrieval.context_builder import (
    ContextBuilder,
)
from src.ai.retrieval.hybrid_search_service import (
    HybridSearchService,
)
from src.core.logging import get_logger

logger = get_logger(__name__)


class RepositorySearchService:
    """
    Repository-scoped semantic search service.

    Pipeline
    --------
    Query
        ↓
    Hybrid Search
        ↓
    Cross Encoder Reranking
        ↓
    Context Builder
        ↓
    Return Search Results
    """

    def __init__(
        self,
    ) -> None:
        self.hybrid_search = HybridSearchService()
        self.reranker = CrossEncoderReranker()
        self.context_builder = ContextBuilder()

    def search(
        self,
        *,
        repository_id: UUID | str,
        query: str,
        top_k: int = 10,
    ) -> dict:
        """
        Perform semantic search within a single repository.
        """

        logger.info(
            "Repository search started | repository=%s query=%s",
            repository_id,
            query,
        )

        search_results = self._hybrid_search(
            repository_id=repository_id,
            query=query,
            top_k=top_k,
        )

        if not search_results:

            logger.info(
                "No search results found.",
            )

            return {
                "query": query,
                "context": "",
                "sources": [],
                "results": [],
            }

        reranked_results = self._rerank(
            query=query,
            search_results=search_results,
            top_k=top_k,
        )

        context = self._build_context(
            reranked_results,
        )

        logger.info(
            "Repository search completed.",
        )

        return {
            "query": query,
            "context": context["context"],
            "sources": context["sources"],
            "results": reranked_results,
        }

    def _hybrid_search(
        self,
        *,
        repository_id: UUID | str,
        query: str,
        top_k: int,
    ):
        """
        Execute repository-scoped hybrid search.
        """

        results = self.hybrid_search.search(
            query=query,
            limit=max(top_k * 5, 25),
            filters={
                "repository_id": str(repository_id),
            },
        )

        logger.info(
            "Hybrid search returned %d chunks.",
            len(results),
        )

        return results

    def _rerank(
        self,
        *,
        query: str,
        search_results,
        top_k: int,
    ):
        """
        Rerank retrieved documents.
        """

        results = self.reranker.rerank(
            query=query,
            documents=search_results,
            top_k=top_k,
        )

        logger.info(
            "Reranking completed. Top results=%d",
            len(results),
        )

        return results

    def _build_context(
        self,
        results,
    ):
        """
        Build LLM context from reranked results.
        """

        context = self.context_builder.build(
            results,
        )

        logger.info(
            "Context built successfully.",
        )

        return context
    