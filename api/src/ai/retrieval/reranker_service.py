"""
Enterprise Reranker Service
"""

from __future__ import annotations

import logging
import time
from typing import Any

from src.ai.rerankers.reranker_factory import RerankerFactory
from src.core.logging import get_logger
from src.core.security import settings

logger = get_logger(__name__)

Document = dict[str, Any]
Documents = list[Document]


class RerankerService:
    """
    Enterprise Reranker Service.

    Responsibilities
    ----------------
    - Orchestrates reranking
    - Handles fallback
    - Logs results
    - Provides graceful degradation

    Actual reranking implementation lives in:
        src.ai.rerankers/
    """

    MIN_HYBRID_SCORE = settings.ai.MIN_HYBRID_SCORE

    def __init__(self) -> None:
        self.reranker = RerankerFactory.get_reranker()

    # ---------------------------------------------------------
    # Public API
    # ---------------------------------------------------------

    def rerank(
        self,
        *,
        query: str,
        documents: Documents,
        top_k: int = 5,
    ) -> Documents:
        """
        Rerank retrieved documents using the configured reranker.

        Falls back to Hybrid Score ranking if reranking fails.
        """

        query = query.strip()

        if (
            not query
            or not documents
            or top_k <= 0
        ):
            return []

        logger.info(
            "Starting reranking | documents=%d top_k=%d",
            len(documents),
            top_k,
        )

        started = time.perf_counter()

        try:
            
            documents = [
                doc
                for doc in documents
                if doc.get("text")
            ]

            ranked_documents = self.reranker.rerank(
                query=query,
                documents=documents,
                top_k=top_k,
            )

            elapsed_ms = (
                time.perf_counter() - started
            ) * 1000

            logger.info(
                "Cross-encoder reranking completed in %.2f ms",
                elapsed_ms,
            )

            self._log_scores(ranked_documents)
            
            knowledge_stats: dict[str, int] = {}

            for doc in ranked_documents:

                knowledge = doc.get(
                    "knowledge_type",
                    "document",
                )

                knowledge_stats[knowledge] = (
                    knowledge_stats.get(
                        knowledge,
                        0,
                    )
                    + 1
                )

            logger.info(
                "Reranked Knowledge Types: %s",
                knowledge_stats,
            )

            return ranked_documents

        except Exception:

            logger.exception(
                "Cross-encoder reranking failed. Falling back to Hybrid Score."
            )

            fallback = self._fallback_rerank(
                documents=documents,
                top_k=top_k,
            )

            logger.warning(
                "Fallback reranking returned %d documents.",
                len(fallback),
            )

            return fallback

    # ---------------------------------------------------------
    # Fallback
    # ---------------------------------------------------------

    def _fallback_rerank(
        self,
        *,
        documents: Documents,
        top_k: int,
    ) -> Documents:
        """
        Fallback ranking using Hybrid Score only.
        """

        ranked_documents = sorted(
            documents,
            key=lambda doc: (
                doc.get(
                    "hybrid_score",
                    0.0,
                ),
                doc.get(
                    "vector_score",
                    0.0,
                ),
            ),
            reverse=True,
        )

        ranked_documents = [
            doc
            for doc in ranked_documents
            if doc.get(
                "hybrid_score",
                0.0,
            ) >= self.MIN_HYBRID_SCORE
        ]

        return ranked_documents[:top_k]

    # ---------------------------------------------------------
    # Debug Logging
    # ---------------------------------------------------------

    def _log_scores(
        self,
        documents: Documents,
    ) -> None:
        """
        Log reranking scores.

        Detailed document scores are logged only in DEBUG mode.
        """

        if not logger.isEnabledFor(logging.DEBUG):
            return

        logger.debug("=" * 80)
        logger.debug("RERANK RESULTS")

        for rank, doc in enumerate(
            documents,
            start=1,
        ):
            logger.debug(
                (
                    "[%d] %s | "
                    "reranker=%.4f | "
                    "hybrid=%.4f | "
                    "vector=%.4f | "
                    "bm25=%.4f"
                ),
                rank,
                f"{doc.get('knowledge_type', 'document')} | "
                f"{doc.get('filename') or doc.get('title')}",
                doc.get(
                    "reranker_score",
                    0.0,
                ),
                doc.get(
                    "hybrid_score",
                    0.0,
                ),
                doc.get(
                    "vector_score",
                    0.0,
                ),
                doc.get(
                    "bm25_score",
                    doc.get(
                        "bm25_normalized",
                        0.0,
                    ),
                ),
            )

        logger.debug("=" * 80)