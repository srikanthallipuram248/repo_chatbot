from __future__ import annotations

import time
from typing import Any
from uuid import UUID

from src.ai.retrieval.reranker_service import (
    RerankerService
)
from src.ai.retrieval.context_builder import (
    ContextBuilder,
)
from src.ai.retrieval.hybrid_search_service import (
    HybridSearchService,
)
from src.core.config import settings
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

    RETRIEVAL_MULTIPLIER = (
        settings.ai.RETRIEVAL_MULTIPLIER
    )

    MIN_RETRIEVAL = (
        settings.ai.MIN_RETRIEVAL
    )

    def __init__(
        self,
    ) -> None:

        self.hybrid_search = HybridSearchService()

        self.reranker = RerankerService()

        self.context_builder = ContextBuilder()

    # ==========================================================
    # Public API
    # ==========================================================

    def search(
        self,
        *,
        repository_id: UUID | str,
        query: str,
        top_k: int = 10,
    ) -> dict[str, Any]:
        """
        Perform semantic search within a repository.
        """

        started = time.perf_counter()

        query = query.strip()

        if not query:
            raise ValueError(
                "Query cannot be empty."
            )

        repository_id = str(
            repository_id
        ).strip()

        if not repository_id:
            raise ValueError(
                "Repository ID is required."
            )

        logger.info(
            (
                "Repository search started | "
                "repository=%s "
                "top_k=%d"
            ),
            repository_id,
            top_k,
        )

        # ------------------------------------------------------
        # Hybrid Search
        # ------------------------------------------------------

        search_results = self._hybrid_search(
            repository_id=repository_id,
            query=query,
            top_k=top_k,
        )

        if not search_results:

            elapsed_ms = (
                time.perf_counter() - started
            ) * 1000

            logger.info(
                "No repository search results."
            )

            return {
                "query": query,
                "context": "",
                "sources": [],
                "results": [],
                "statistics": {
                    "retrieved": 0,
                    "reranked": 0,
                    "sources": 0,
                    "average_score": 0.0,
                    "elapsed_ms": elapsed_ms,
                },
            }

        # ------------------------------------------------------
        # Cross Encoder Reranking
        # ------------------------------------------------------

        reranked_results = self._rerank(
            query=query,
            search_results=search_results,
            top_k=top_k,
        )

        # ------------------------------------------------------
        # Context Builder
        # ------------------------------------------------------

        context = self._build_context(
            reranked_results,
        )

        elapsed_ms = (
            time.perf_counter() - started
        ) * 1000

        average_score = self._average_score(
            reranked_results,
        )

        logger.info(
            (
                "Repository search completed | "
                "retrieved=%d "
                "reranked=%d "
                "sources=%d "
                "time=%.2f ms"
            ),
            len(search_results),
            len(reranked_results),
            len(context["sources"]),
            elapsed_ms,
        )

        return {
            "query": query,
            "context": context["context"],
            "sources": context["sources"],
            "results": reranked_results,
            "statistics": {
                "retrieved": len(search_results),
                "reranked": len(reranked_results),
                "sources": len(
                    context["sources"]
                ),
                "average_score": average_score,
                "elapsed_ms": elapsed_ms,
            },
        }

    # ==========================================================
    # Hybrid Search
    # ==========================================================

    def _hybrid_search(
        self,
        *,
        repository_id: str,
        query: str,
        top_k: int,
    ) -> list[dict[str, Any]]:
        """
        Execute repository-scoped hybrid search.
        """

        retrieval_limit = max(
            top_k
            * self.RETRIEVAL_MULTIPLIER,
            self.MIN_RETRIEVAL,
        )

        logger.info(
            "Hybrid retrieval limit=%d",
            retrieval_limit,
        )

        results = self.hybrid_search.search(
            query=query,
            limit=retrieval_limit,
            filters={
                "repository_id": repository_id,
            },
        )

        logger.info(
            "Hybrid search returned %d chunks.",
            len(results),
        )

        return results

    # ==========================================================
    # Reranking
    # ==========================================================

    def _rerank(
        self,
        *,
        query: str,
        search_results: list[
            dict[str, Any]
        ],
        top_k: int,
    ) -> list[dict[str, Any]]:
        """
        Rerank retrieved chunks.
        """

        results = self.reranker.rerank(
            query=query,
            documents=search_results,
            top_k=top_k,
        )

        logger.info(
            "Reranker selected %d chunks.",
            len(results),
        )

        return results

    # ==========================================================
    # Context Builder
    # ==========================================================

    def _build_context(
        self,
        results: list[
            dict[str, Any]
        ],
    ) -> dict[str, Any]:
        """
        Build LLM context.
        """

        context = self.context_builder.build(
            results,
        )

        logger.debug(
            (
                "Context built | "
                "characters=%d "
                "sources=%d"
            ),
            len(context["context"]),
            len(context["sources"]),
        )

        return context

    # ==========================================================
    # Helpers
    # ==========================================================

    @staticmethod
    def _average_score(
        results: list[
            dict[str, Any]
        ],
    ) -> float:

        if not results:
            return 0.0

        scores = [
            document.get(
                "reranker_score",
                document.get(
                    "hybrid_score",
                    0.0,
                ),
            )
            for document in results
        ]

        return round(
            sum(scores) / len(scores),
            4,
        )