"""
Generic enterprise document / knowledge search tool.

Pipeline:

Query
  ↓
Scoped Hybrid Retrieval
  ↓
Cross-Encoder Reranking
  ↓
Deduplication
  ↓
Final Scoring
  ↓
Context Building
  ↓
Context + Sources + Ranked Documents
"""

from __future__ import annotations

import logging
import time
from typing import Any

from sqlalchemy.orm import Session

from src.ai.retrieval.context_builder import ContextBuilder
from src.ai.retrieval.hybrid_search_service import HybridSearchService
from src.ai.retrieval.reranker_service import RerankerService
from src.ai.tools.base_tool import BaseTool
from src.core.config import settings


logger = logging.getLogger(__name__)


class DocumentSearchTool(BaseTool):
    """
    Generic enterprise knowledge retrieval capability.

    This tool is responsible for:

    1. Building retrieval filters.
    2. Running hybrid semantic + lexical search.
    3. Reranking retrieved chunks.
    4. Removing duplicate chunks.
    5. Building final context.
    6. Returning supporting sources.
    """

    DEFAULT_RETRIEVAL_LIMIT = 50
    DEFAULT_TOP_K = 8

    def __init__(
        self,
        db: Session,
    ) -> None:
        """
        Initialize document search.

        The database session is required because BM25 retrieval
        uses PostgreSQL document chunks as an independent lexical
        retrieval corpus.
        """

        self.db = db

        self.hybrid_search = HybridSearchService(
            db=db,
        )

        self.reranker = RerankerService()

        self.context_builder = ContextBuilder()

        self.min_relevance = getattr(
            settings.ai,
            "MIN_DOCUMENT_RELEVANCE",
            0.0,
        )

    # =========================================================
    # Metadata
    # =========================================================

    @property
    def name(self) -> str:
        return "document_search"

    @property
    def description(self) -> str:
        return (
            "Search enterprise knowledge using semantic and "
            "keyword retrieval with optional document, "
            "repository, file and knowledge-type scopes."
        )

    # =========================================================
    # Execute
    # =========================================================

    async def execute(
        self,
        *,
        query: str | None = None,
        question: str | None = None,
        document_ids: list[int] | None = None,
        repository_id: str | None = None,
        knowledge_type: str | list[str] | None = None,
        filename: str | None = None,
        limit: int = DEFAULT_RETRIEVAL_LIMIT,
        top_k: int = DEFAULT_TOP_K,
    ) -> dict[str, Any]:
        """
        Execute enterprise document retrieval.

        Supports:

        - semantic search
        - BM25 lexical search
        - exact technical terms
        - document scoping
        - repository scoping
        - filename scoping
        - knowledge-type scoping
        - reranking
        - source generation
        """

        query = (
            query
            or question
            or ""
        ).strip()

        if not query:
            return self._empty_result()

        if limit <= 0:
            limit = self.DEFAULT_RETRIEVAL_LIMIT

        if top_k <= 0:
            top_k = self.DEFAULT_TOP_K

        started = time.perf_counter()

        # =====================================================
        # Build Retrieval Filters
        # =====================================================

        filters = self._build_filters(
            document_ids=document_ids,
            repository_id=repository_id,
            knowledge_type=knowledge_type,
            filename=filename,
        )

        logger.info(
            "Knowledge search started | "
            "query=%r | filters=%s | limit=%d | top_k=%d",
            query,
            filters,
            limit,
            top_k,
        )

        try:

            # =================================================
            # 1. Hybrid Retrieval
            # =================================================

            retrieved = self.hybrid_search.search(
                query=query,
                limit=max(
                    limit,
                    self.DEFAULT_RETRIEVAL_LIMIT,
                ),
                filters=filters,
            )

            logger.info(
                "Hybrid retrieval | candidates=%d",
                len(retrieved),
            )

            if not retrieved:

                logger.info(
                    "No documents retrieved | query=%r",
                    query,
                )

                return self._empty_result(
                    elapsed_ms=self._elapsed(
                        started
                    )
                )

            # =================================================
            # 2. Reranking
            # =================================================

            reranked = self.reranker.rerank(
                query=query,
                documents=retrieved,
                top_k=top_k,
            )

            logger.info(
                "Reranking | candidates=%d returned=%d",
                len(retrieved),
                len(reranked),
            )

            if not reranked:

                logger.info(
                    "Reranker returned no results | query=%r",
                    query,
                )

                return self._empty_result(
                    elapsed_ms=self._elapsed(
                        started
                    )
                )

            # =================================================
            # 3. Deduplicate
            # =================================================

            reranked = self._deduplicate(
                reranked
            )

            # =================================================
            # 4. Final Scoring
            # =================================================

            reranked = self._apply_final_scores(
                documents=reranked,
                explicit_scope=bool(
                    document_ids
                    or repository_id
                    or knowledge_type
                    or filename
                ),
            )

            if not reranked:

                logger.info(
                    "All results removed by relevance filtering | "
                    "query=%r",
                    query,
                )

                return self._empty_result(
                    elapsed_ms=self._elapsed(
                        started
                    )
                )

            # =================================================
            # 5. Context Building
            # =================================================

            context_result = (
                self.context_builder.build(
                    reranked
                )
            )

            context = str(
                context_result.get(
                    "context",
                    "",
                )
                or ""
            ).strip()

            sources = (
                context_result.get(
                    "sources"
                )
                or []
            )

            # =================================================
            # 6. Statistics
            # =================================================

            elapsed_ms = self._elapsed(
                started
            )

            statistics = self._statistics(
                chunks=reranked,
                retrieved_count=len(
                    retrieved
                ),
                elapsed_ms=elapsed_ms,
            )

            logger.info(
                "Knowledge search completed | "
                "query=%r | retrieved=%d | returned=%d | "
                "sources=%d | context=%d chars | "
                "latency=%.2f ms",
                query,
                len(retrieved),
                len(reranked),
                len(sources),
                len(context),
                elapsed_ms,
            )

            # =================================================
            # Important Retrieval Diagnostics
            # =================================================

            if reranked:

                top = reranked[0]

                logger.info(
                    "Top document result | "
                    "chunk_id=%s | document_id=%s | "
                    "filename=%s | page=%s | "
                    "vector=%.4f | bm25=%.4f | "
                    "hybrid=%.4f | reranker=%.4f",
                    top.get(
                        "chunk_id"
                    ),
                    top.get(
                        "document_id"
                    ),
                    top.get(
                        "filename"
                    ),
                    top.get(
                        "page_number"
                    ),
                    self._float(
                        top.get(
                            "vector_score"
                        )
                    ),
                    self._float(
                        top.get(
                            "bm25_normalized"
                        )
                    ),
                    self._float(
                        top.get(
                            "hybrid_score"
                        )
                    ),
                    self._float(
                        top.get(
                            "reranker_score"
                        )
                    ),
                )

            # =================================================
            # Final Result
            # =================================================

            return {
                "context": context,

                "sources": sources,

                "documents": reranked,

                "documents_found": bool(
                    reranked
                ),

                "statistics": statistics,
            }

        except Exception:

            logger.exception(
                "Knowledge search failed | query=%r",
                query,
            )

            raise

    # =========================================================
    # Filters
    # =========================================================

    @staticmethod
    def _build_filters(
        *,
        document_ids: list[int] | None,
        repository_id: str | None,
        knowledge_type: str | list[str] | None,
        filename: str | None,
    ) -> dict[str, Any] | None:

        filters: dict[str, Any] = {}

        # -----------------------------------------------------
        # Document scope
        # -----------------------------------------------------

        if document_ids:

            filters["document_id"] = [
                int(document_id)
                for document_id in document_ids
            ]

        # -----------------------------------------------------
        # Repository scope
        # -----------------------------------------------------

        if repository_id:

            repository_id = (
                repository_id.strip()
            )

            if repository_id:

                filters[
                    "repository_id"
                ] = repository_id

        # -----------------------------------------------------
        # Knowledge type
        # -----------------------------------------------------

        if knowledge_type:

            if isinstance(
                knowledge_type,
                list,
            ):

                cleaned = [
                    str(value).strip()
                    for value in knowledge_type
                    if str(value).strip()
                ]

                if cleaned:

                    filters[
                        "knowledge_type"
                    ] = cleaned

            else:

                value = str(
                    knowledge_type
                ).strip()

                if value:

                    filters[
                        "knowledge_type"
                    ] = value

        # -----------------------------------------------------
        # Filename
        # -----------------------------------------------------

        if filename:

            filename = filename.strip()

            if filename:

                filters[
                    "filename"
                ] = filename

        return filters or None

    # =========================================================
    # Final Scoring
    # =========================================================

    def _apply_final_scores(
        self,
        *,
        documents: list[
            dict[str, Any]
        ],
        explicit_scope: bool,
    ) -> list[
        dict[str, Any]
    ]:

        results: list[
            dict[str, Any]
        ] = []

        for document in documents:

            score = self._score(
                document
            )

            item = document.copy()

            item[
                "final_score"
            ] = score

            # -------------------------------------------------
            # Explicit scope
            # -------------------------------------------------
            #
            # If the user explicitly selected a document,
            # repository, knowledge type or filename, don't
            # aggressively remove the result using the global
            # relevance threshold.
            #
            # Reranking already determines the ordering.
            # -------------------------------------------------

            if explicit_scope:

                results.append(
                    item
                )

                continue

            # -------------------------------------------------
            # Normal global search
            # -------------------------------------------------

            if score >= self.min_relevance:

                results.append(
                    item
                )

        return results

    # =========================================================
    # Score
    # =========================================================

    @staticmethod
    def _score(
        document: dict[str, Any],
    ) -> float:

        # Prefer reranker score.

        for key in (
            "reranker_score",
            "hybrid_score",
            "vector_score",
            "bm25_normalized",
        ):

            value = document.get(
                key
            )

            if value is None:
                continue

            try:

                return float(
                    value
                )

            except (
                TypeError,
                ValueError,
            ):

                continue

        return 0.0

    # =========================================================
    # Deduplication
    # =========================================================

    @staticmethod
    def _deduplicate(
        documents: list[
            dict[str, Any]
        ],
    ) -> list[
        dict[str, Any]
    ]:

        seen: set[str] = set()

        results: list[
            dict[str, Any]
        ] = []

        for document in documents:

            key = (
                DocumentSearchTool
                ._document_key(
                    document
                )
            )

            if key in seen:
                continue

            seen.add(key)

            results.append(
                document
            )

        return results

    @staticmethod
    def _document_key(
        document: dict[str, Any],
    ) -> str:

        # -----------------------------------------------------
        # Best identity: database chunk ID
        # -----------------------------------------------------

        if document.get(
            "chunk_id"
        ) is not None:

            return (
                f"chunk:"
                f"{document['chunk_id']}"
            )

        # -----------------------------------------------------
        # Second identity: document + chunk
        # -----------------------------------------------------

        document_id = document.get(
            "document_id"
        )

        chunk_index = document.get(
            "chunk_index"
        )

        if (
            document_id is not None
            and chunk_index is not None
        ):

            return (
                f"document:"
                f"{document_id}:"
                f"chunk:"
                f"{chunk_index}"
            )

        # -----------------------------------------------------
        # Generic fallback
        # -----------------------------------------------------

        return "|".join(
            str(
                document.get(
                    field,
                    "",
                )
            )
            for field in (
                "repository_id",
                "filename",
                "page_number",
                "chunk_index",
            )
        )

    # =========================================================
    # Statistics
    # =========================================================

    @staticmethod
    def _statistics(
        *,
        chunks: list[
            dict[str, Any]
        ],
        retrieved_count: int,
        elapsed_ms: float,
    ) -> dict[str, Any]:

        knowledge_types: dict[
            str,
            int,
        ] = {}

        file_types: dict[
            str,
            int,
        ] = {}

        extensions: dict[
            str,
            int,
        ] = {}

        repositories: set[str] = set()

        image_results = 0

        document_results = 0

        drive_results = 0

        for chunk in chunks:

            # -------------------------------------------------
            # Knowledge type
            # -------------------------------------------------

            knowledge_type = (
                chunk.get(
                    "knowledge_type"
                )
                or "document"
            )

            knowledge_types[
                str(
                    knowledge_type
                )
            ] = (
                knowledge_types.get(
                    str(
                        knowledge_type
                    ),
                    0,
                )
                + 1
            )

            # -------------------------------------------------
            # File type
            # -------------------------------------------------

            file_type = (
                chunk.get(
                    "file_type"
                )
                or "unknown"
            )

            file_types[
                str(
                    file_type
                )
            ] = (
                file_types.get(
                    str(
                        file_type
                    ),
                    0,
                )
                + 1
            )

            # -------------------------------------------------
            # Extension
            # -------------------------------------------------

            extension = (
                chunk.get(
                    "extension"
                )
                or "unknown"
            )

            extensions[
                str(
                    extension
                )
            ] = (
                extensions.get(
                    str(
                        extension
                    ),
                    0,
                )
                + 1
            )

            # -------------------------------------------------
            # Repository
            # -------------------------------------------------

            repository_id = chunk.get(
                "repository_id"
            )

            if repository_id:

                repositories.add(
                    str(
                        repository_id
                    )
                )

            # -------------------------------------------------
            # Drive
            # -------------------------------------------------

            if chunk.get(
                "drive_file_id"
            ):

                drive_results += 1

            # -------------------------------------------------
            # Image / Document
            # -------------------------------------------------

            if (
                knowledge_type
                == "image"
            ):

                image_results += 1

            else:

                document_results += 1

        return {
            "retrieved_count": (
                retrieved_count
            ),

            "returned_count": (
                len(chunks)
            ),

            "knowledge_types": (
                knowledge_types
            ),

            "file_types": (
                file_types
            ),

            "extensions": (
                extensions
            ),

            "repositories": list(
                repositories
            ),

            "image_results": (
                image_results
            ),

            "document_results": (
                document_results
            ),

            "drive_results": (
                drive_results
            ),

            "elapsed_ms": round(
                elapsed_ms,
                2,
            ),
        }

    # =========================================================
    # Utilities
    # =========================================================

    @staticmethod
    def _float(
        value: Any,
    ) -> float:

        try:

            return float(
                value or 0.0
            )

        except (
            TypeError,
            ValueError,
        ):

            return 0.0

    @staticmethod
    def _elapsed(
        started: float,
    ) -> float:

        return (
            time.perf_counter()
            - started
        ) * 1000

    # =========================================================
    # Empty Result
    # =========================================================

    @staticmethod
    def _empty_result(
        *,
        elapsed_ms: float = 0.0,
    ) -> dict[str, Any]:

        return {
            "context": "",

            "sources": [],

            "documents": [],

            "documents_found": False,

            "statistics": {
                "retrieved_count": 0,
                "returned_count": 0,
                "knowledge_types": {},
                "file_types": {},
                "extensions": {},
                "repositories": [],
                "image_results": 0,
                "document_results": 0,
                "drive_results": 0,
                "elapsed_ms": round(
                    elapsed_ms,
                    2,
                ),
            },
        }