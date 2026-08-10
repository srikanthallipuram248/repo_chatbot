from __future__ import annotations

import time
from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session

from src.ai.retrieval.context_builder import ContextBuilder
from src.ai.retrieval.hybrid_search_service import HybridSearchService
from src.ai.retrieval.reranker_service import RerankerService
from src.core.config import settings
from src.core.logging import get_logger


logger = get_logger(__name__)


class RepositorySearchService:
    """
    Repository-scoped semantic and lexical search service.

    Pipeline
    --------
        Query
            ↓
        Repository-scoped Hybrid Search
            ├── Qdrant semantic search
            └── Repository BM25 search
            ↓
        Reciprocal Rank Fusion
            ↓
        Cross Encoder Reranking
            ↓
        Context Builder
            ↓
        Repository Search Results
    """

    RETRIEVAL_MULTIPLIER = settings.ai.RETRIEVAL_MULTIPLIER
    MIN_RETRIEVAL = settings.ai.MIN_RETRIEVAL

    def __init__(
        self,
        db: Session,
    ) -> None:
        """
        Initialize repository search services.

        The database session is required because the shared
        HybridSearchService uses PostgreSQL for document BM25
        retrieval and repository-scoped retrieval uses the same
        retrieval infrastructure.
        """

        self.db = db

        self.hybrid_search = HybridSearchService(
            db=db,
        )

        self.reranker = RerankerService()

        self.context_builder = ContextBuilder()

    # ==========================================================
    # PUBLIC API
    # ==========================================================

    def search(
        self,
        *,
        repository_id: UUID | str,
        query: str,
        top_k: int = 10,
    ) -> dict[str, Any]:
        """
        Perform semantic and lexical search within one repository.

        Repository isolation is enforced by passing repository_id
        into HybridSearchService.
        """

        started = time.perf_counter()

        # ------------------------------------------------------
        # Validate query
        # ------------------------------------------------------

        query = (query or "").strip()

        if not query:
            raise ValueError(
                "Query cannot be empty."
            )

        # ------------------------------------------------------
        # Normalize repository ID
        # ------------------------------------------------------

        repository_id = str(
            repository_id
        ).strip()

        if not repository_id:
            raise ValueError(
                "Repository ID is required."
            )

        # ------------------------------------------------------
        # Normalize top_k
        # ------------------------------------------------------

        try:
            top_k = int(top_k)
        except (
            TypeError,
            ValueError,
        ):
            top_k = 10

        top_k = max(
            1,
            top_k,
        )

        logger.info(
            (
                "Repository search started | "
                "repository=%s | "
                "top_k=%d"
            ),
            repository_id,
            top_k,
        )

        # ======================================================
        # 1. HYBRID SEARCH
        # ======================================================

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
                (
                    "No repository search results | "
                    "repository=%s | "
                    "query=%r"
                ),
                repository_id,
                query,
            )

            return {
                "query": query,
                "repository_id": repository_id,
                "context": "",
                "sources": [],
                "results": [],
                "statistics": {
                    "retrieved": 0,
                    "reranked": 0,
                    "sources": 0,
                    "average_score": 0.0,
                    "elapsed_ms": round(
                        elapsed_ms,
                        2,
                    ),
                },
            }

        # ======================================================
        # 2. RERANK
        # ======================================================

        reranked_results = self._rerank(
            query=query,
            search_results=search_results,
            top_k=top_k,
        )

        # ======================================================
        # 3. CONTEXT
        # ======================================================

        context = self._build_context(
            reranked_results,
        )

        # ======================================================
        # 4. FINAL STATISTICS
        # ======================================================

        elapsed_ms = (
            time.perf_counter() - started
        ) * 1000

        average_score = self._average_score(
            reranked_results,
        )

        logger.info(
            (
                "Repository search completed | "
                "repository=%s | "
                "retrieved=%d | "
                "reranked=%d | "
                "sources=%d | "
                "average_score=%.4f | "
                "time=%.2f ms"
            ),
            repository_id,
            len(search_results),
            len(reranked_results),
            len(context["sources"]),
            average_score,
            elapsed_ms,
        )

        return {
            "query": query,
            "repository_id": repository_id,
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
                "elapsed_ms": round(
                    elapsed_ms,
                    2,
                ),
            },
        }

    # ==========================================================
    # HYBRID SEARCH
    # ==========================================================

    def _hybrid_search(
        self,
        *,
        repository_id: str,
        query: str,
        top_k: int,
    ) -> list[dict[str, Any]]:
        """
        Execute repository-scoped hybrid retrieval.

        HybridSearchService performs:

            Qdrant semantic retrieval
                    +
            Repository-scoped BM25 retrieval
                    ↓
                   RRF
        """

        retrieval_limit = max(
            top_k
            * self.RETRIEVAL_MULTIPLIER,
            self.MIN_RETRIEVAL,
        )

        logger.info(
            (
                "Repository hybrid retrieval | "
                "repository=%s | "
                "retrieval_limit=%d"
            ),
            repository_id,
            retrieval_limit,
        )

        results = self.hybrid_search.search(
            query=query,
            limit=retrieval_limit,
            filters={
                "repository_id": repository_id,
                "source_type": "repository",
            },
        )

        if not results:
            logger.info(
                (
                    "Repository hybrid retrieval returned "
                    "zero results | repository=%s"
                ),
                repository_id,
            )

            return []

        # ------------------------------------------------------
        # Defensive repository isolation
        # ------------------------------------------------------

        safe_results: list[
            dict[str, Any]
        ] = []

        for result in results:

            result_repository_id = result.get(
                "repository_id"
            )

            if result_repository_id is None:

                payload = result.get(
                    "payload"
                )

                if isinstance(
                    payload,
                    dict,
                ):
                    result_repository_id = (
                        payload.get(
                            "repository_id"
                        )
                    )

            if result_repository_id is None:
                logger.warning(
                    (
                        "Repository result missing "
                        "repository_id; skipping result."
                    )
                )
                continue

            if str(
                result_repository_id
            ) != repository_id:

                logger.warning(
                    (
                        "Repository isolation rejected "
                        "result | expected=%s | actual=%s"
                    ),
                    repository_id,
                    result_repository_id,
                )

                continue

            safe_results.append(
                result
            )

        logger.info(
            (
                "Repository hybrid search completed | "
                "repository=%s | "
                "raw=%d | "
                "safe=%d"
            ),
            repository_id,
            len(results),
            len(safe_results),
        )

        return safe_results

    # ==========================================================
    # RERANKING
    # ==========================================================

    def _rerank(
        self,
        *,
        query: str,
        search_results: list[
            dict[str, Any]
        ],
        top_k: int,
    ) -> list[
        dict[str, Any]
    ]:
        """
        Rerank repository retrieval candidates.
        """

        if not search_results:
            return []

        results = self.reranker.rerank(
            query=query,
            documents=search_results,
            top_k=top_k,
        )

        logger.info(
            "Repository reranker selected %d chunks.",
            len(results),
        )

        return results

    # ==========================================================
    # CONTEXT BUILDER
    # ==========================================================

    def _build_context(
        self,
        results: list[
            dict[str, Any]
        ],
    ) -> dict[str, Any]:
        """
        Build LLM-ready repository context.
        """

        if not results:
            return {
                "context": "",
                "sources": [],
            }

        context = self.context_builder.build(
            results,
        )

        # ------------------------------------------------------
        # Defensive normalization
        # ------------------------------------------------------

        if not isinstance(
            context,
            dict,
        ):
            logger.warning(
                "ContextBuilder returned invalid context."
            )

            return {
                "context": "",
                "sources": [],
            }

        context_text = context.get(
            "context",
            "",
        )

        sources = context.get(
            "sources",
            [],
        )

        if not isinstance(
            context_text,
            str,
        ):
            context_text = str(
                context_text or ""
            )

        if not isinstance(
            sources,
            list,
        ):
            sources = []

        logger.debug(
            (
                "Repository context built | "
                "characters=%d | "
                "sources=%d"
            ),
            len(context_text),
            len(sources),
        )

        return {
            "context": context_text,
            "sources": sources,
        }

    # ==========================================================
    # SCORE
    # ==========================================================

    @staticmethod
    def _average_score(
        results: list[
            dict[str, Any]
        ],
    ) -> float:
        """
        Calculate average final retrieval score.

        Priority:

            reranker_score
            ↓
            hybrid_score
            ↓
            rrf_score
            ↓
            vector_score
        """

        if not results:
            return 0.0

        scores: list[float] = []

        for document in results:

            score = document.get(
                "reranker_score"
            )

            if score is None:
                score = document.get(
                    "hybrid_score"
                )

            if score is None:
                score = document.get(
                    "rrf_score"
                )

            if score is None:
                score = document.get(
                    "vector_score"
                )

            try:
                scores.append(
                    float(
                        score or 0.0
                    )
                )

            except (
                TypeError,
                ValueError,
            ):
                scores.append(
                    0.0
                )

        if not scores:
            return 0.0

        return round(
            sum(scores) / len(scores),
            4,
        )