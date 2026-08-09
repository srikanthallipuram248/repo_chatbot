from __future__ import annotations

import logging
import time
from typing import Any

from src.ai.rerankers.reranker_factory import RerankerFactory
from src.core.logging import get_logger

logger = get_logger(__name__)

Document = dict[str, Any]
Documents = list[Document]


class RerankerService:
    """
    Generic final-stage retrieval reranker.

    Pipeline:

        Hybrid candidates
              ↓
          Reranker
              ↓
        Final Top-K

    If the configured reranker fails, the service falls back
    to the existing retrieval ranking.
    """

    def __init__(self) -> None:
        self.reranker = RerankerFactory.get_reranker()

    # =========================================================
    # Public API
    # =========================================================

    def rerank(
        self,
        *,
        query: str,
        documents: Documents,
        top_k: int = 5,
    ) -> Documents:
        """
        Rerank retrieval candidates for the current query.
        """

        query = (query or "").strip()

        if not query or not documents or top_k <= 0:
            return []

        candidates = self._prepare_candidates(
            documents
        )

        if not candidates:
            return []

        started = time.perf_counter()

        try:

            results = self.reranker.rerank(
                query=query,
                documents=candidates,
                top_k=top_k,
            )

            results = self._validate_results(
                results,
                candidates,
                top_k,
            )

            logger.info(
                "Reranking completed | "
                "candidates=%d returned=%d latency_ms=%.2f",
                len(candidates),
                len(results),
                (time.perf_counter() - started) * 1000,
            )

            return results

        except Exception:

            logger.exception(
                "Reranking failed; using retrieval ranking."
            )

            return self._fallback(
                candidates,
                top_k,
            )

    # =========================================================
    # Candidate Preparation
    # =========================================================

    @staticmethod
    def _prepare_candidates(
        documents: Documents,
    ) -> Documents:
        """
        Keep only usable retrieval candidates.

        Metadata and retrieval scores are preserved.
        """

        candidates: Documents = []

        for document in documents:

            text = document.get("text")

            if not isinstance(text, str):
                continue

            text = text.strip()

            if not text:
                continue

            item = document.copy()
            item["text"] = text

            candidates.append(item)

        return candidates

    # =========================================================
    # Result Validation
    # =========================================================

    @staticmethod
    def _validate_results(
        results: Documents | None,
        candidates: Documents,
        top_k: int,
    ) -> Documents:
        """
        Validate reranker output.

        If the reranker returns nothing useful, fall back
        to the original candidate ranking.
        """

        if not results:
            return RerankerService._fallback(
                candidates,
                top_k,
            )

        valid_ids = {
            RerankerService._identity(
                document
            )
            for document in candidates
        }

        validated: Documents = []
        seen: set[tuple[Any, ...]] = set()

        for result in results:

            if not isinstance(
                result,
                dict,
            ):
                continue

            identity = (
                RerankerService._identity(
                    result
                )
            )

            if identity not in valid_ids:
                continue

            if identity in seen:
                continue

            seen.add(identity)

            validated.append(result)

            if len(validated) >= top_k:
                break

        if not validated:
            return RerankerService._fallback(
                candidates,
                top_k,
            )

        return validated

    # =========================================================
    # Fallback
    # =========================================================

    @staticmethod
    def _fallback(
        documents: Documents,
        top_k: int,
    ) -> Documents:
        """
        Preserve the best available retrieval ranking.

        Priority:

            hybrid
            ↓
            vector
            ↓
            BM25
            ↓
            RRF
        """

        ranked = sorted(
            documents,
            key=lambda document: (
                RerankerService._score(
                    document,
                    "hybrid_score",
                ),
                RerankerService._score(
                    document,
                    "vector_score",
                ),
                RerankerService._score(
                    document,
                    "bm25_normalized",
                ),
                RerankerService._score(
                    document,
                    "rrf_score",
                ),
            ),
            reverse=True,
        )

        return ranked[:top_k]

    # =========================================================
    # Helpers
    # =========================================================

    @staticmethod
    def _score(
        document: Document,
        field: str,
    ) -> float:

        try:
            return float(
                document.get(
                    field,
                    0.0,
                )
                or 0.0
            )

        except (
            TypeError,
            ValueError,
        ):
            return 0.0

    @staticmethod
    def _identity(
        document: Document,
    ) -> tuple[Any, ...]:
        """
        Identify a retrieval chunk.

        Chunk ID is preferred because it is globally unique
        inside the application's knowledge index.

        Fallback metadata supports future knowledge modules.
        """

        chunk_id = document.get(
            "chunk_id"
        )

        if chunk_id is not None:
            return (
                "chunk",
                str(chunk_id),
            )

        return (
            "source",
            str(
                document.get(
                    "document_id"
                )
            ),
            str(
                document.get(
                    "repository_id"
                )
            ),
            str(
                document.get(
                    "filename"
                )
            ),
            str(
                document.get(
                    "page_number"
                )
            ),
            str(
                document.get(
                    "chunk_index"
                )
            ),
        )