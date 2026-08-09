"""
Generic enterprise hybrid retrieval service.

Dense retrieval
        +
Lexical BM25 retrieval
        ↓
Reciprocal Rank Fusion
        ↓
Hybrid ranking

Important:
- Qdrant provides semantic retrieval.
- PostgreSQL document chunks provide independent lexical retrieval.
- BM25 is NOT limited to Qdrant candidates.
- This allows exact terms such as GTUBE, JWT, IDs,
  acronyms and technical identifiers to be retrieved.
"""

from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from src.ai.embeddings.embedding_service import EmbeddingService
from src.ai.retrieval.bm25_service import BM25Service
from src.ai.retrieval.reciprocal_rank_fusion import (
    ReciprocalRankFusion,
)
from src.ai.vectorstores.qdrant_service import QdrantService

from src.core.config import settings
from src.core.logging import get_logger

from src.modules.documents.repositories.document_chunk_repository import (
    DocumentChunkRepository,
)


logger = get_logger(__name__)


class HybridSearchService:
    """
    Generic enterprise hybrid retrieval service.

    Retrieval flow:

        Query
          │
          ├───────────────┐
          ↓               ↓
       Qdrant           PostgreSQL
       Vector           Document Chunks
       Search           Lexical Corpus
          │               │
          │               ↓
          │             BM25
          │               │
          └───────┬───────┘
                  ↓
             RRF Fusion
                  ↓
             Hybrid Score
                  ↓
              Deduplicate
                  ↓
              Final Top-K
    """

    DEFAULT_LIMIT = 20
    DEFAULT_CANDIDATE_LIMIT = 100

    def __init__(
        self,
        db: Session,
        embedding_service: EmbeddingService | None = None,
        vector_store: QdrantService | None = None,
        bm25_service: BM25Service | None = None,
        chunk_repository: DocumentChunkRepository | None = None,
    ) -> None:

        self.db = db

        # -----------------------------------------------------
        # Embeddings
        # -----------------------------------------------------

        self.embedding_service = (
            embedding_service
            or EmbeddingService()
        )

        # -----------------------------------------------------
        # Vector Store
        # -----------------------------------------------------

        self.vector_store = (
            vector_store
            or QdrantService()
        )

        # -----------------------------------------------------
        # BM25
        # -----------------------------------------------------

        self.bm25_service = (
            bm25_service
            or BM25Service()
        )

        # -----------------------------------------------------
        # PostgreSQL document chunks
        # -----------------------------------------------------

        self.document_chunk_repository = (
            chunk_repository
            or DocumentChunkRepository(db)
        )

        # -----------------------------------------------------
        # Retrieval configuration
        # -----------------------------------------------------

        self.vector_weight = getattr(
            settings.ai,
            "VECTOR_WEIGHT",
            0.60,
        )

        self.bm25_weight = getattr(
            settings.ai,
            "BM25_WEIGHT",
            0.40,
        )

        self.minimum_score = getattr(
            settings.ai,
            "MIN_HYBRID_SCORE",
            0.05,
        )

        self.candidate_limit = getattr(
            settings.ai,
            "HYBRID_CANDIDATE_LIMIT",
            self.DEFAULT_CANDIDATE_LIMIT,
        )

        self.rrf_k = getattr(
            settings.ai,
            "RRF_K",
            60,
        )

        self.vector_threshold = getattr(
            settings.ai,
            "HYBRID_VECTOR_THRESHOLD",
            0.0,
        )

        self._validate_weights()

        logger.info(
            "HybridSearchService initialized | "
            "vector_weight=%.2f | bm25_weight=%.2f | "
            "candidate_limit=%d | minimum_score=%.4f",
            self.vector_weight,
            self.bm25_weight,
            self.candidate_limit,
            self.minimum_score,
        )

    # =========================================================
    # Public API
    # =========================================================

    def search(
        self,
        *,
        query: str,
        limit: int = DEFAULT_LIMIT,
        filters: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        """
        Execute hybrid semantic + lexical retrieval.

        IMPORTANT:

        BM25 retrieval is independent from Qdrant retrieval.

        This means a document containing an exact term such as:

            GTUBE

        can still be retrieved even when the Qdrant semantic
        search does not return that chunk.
        """

        query = (query or "").strip()

        if not query:
            return []

        limit = max(
            1,
            limit,
        )

        candidate_limit = max(
            self.candidate_limit,
            limit * 5,
            50,
        )

        logger.info(
            (
                "Hybrid search started | "
                "query=%r | limit=%d | candidates=%d | filters=%s"
            ),
            query,
            limit,
            candidate_limit,
            filters,
        )

        # =====================================================
        # 1. Dense Retrieval
        # =====================================================

        vector_results: list[dict[str, Any]] = []

        try:

            embedding = (
                self.embedding_service.embed_text(
                    query
                )
            )

            vector_results = (
                self.vector_store.search_vectors(
                    embedding=embedding,
                    limit=candidate_limit,
                    score_threshold=self.vector_threshold,
                    filters=filters,
                )
                or []
            )

        except Exception:

            logger.exception(
                "Dense retrieval failed. "
                "Continuing with lexical retrieval."
            )

            vector_results = []

        logger.info(
            "Dense candidates=%d",
            len(vector_results),
        )

        # =====================================================
        # 2. Independent BM25 Retrieval
        # =====================================================

        bm25_documents = (
            self._load_bm25_documents(
                filters=filters,
                limit=candidate_limit,
            )
        )

        logger.info(
            "BM25 corpus candidates=%d",
            len(bm25_documents),
        )

        bm25_results: list[dict[str, Any]] = []

        if bm25_documents:

            try:

                bm25_results = (
                    self.bm25_service.search(
                        query=query,
                        documents=bm25_documents,
                        limit=candidate_limit,
                    )
                    or []
                )

            except Exception:

                logger.exception(
                    "BM25 retrieval failed."
                )

        logger.info(
            "BM25 candidates=%d",
            len(bm25_results),
        )

        # =====================================================
        # 3. No candidates
        # =====================================================

        if not vector_results and not bm25_results:

            logger.info(
                "No hybrid candidates found."
            )

            return []

        # =====================================================
        # 4. Reciprocal Rank Fusion
        # =====================================================

        try:

            fused = ReciprocalRankFusion().fuse(
                vector_results=vector_results,
                bm25_results=bm25_results,
                k=self.rrf_k,
            )

        except Exception:

            logger.exception(
                "RRF fusion failed."
            )

            # Safe fallback:
            # prefer BM25 results because they are especially
            # important for exact document terms.
            fused = (
                bm25_results
                if bm25_results
                else vector_results
            )

        if not fused:
            return []

        # =====================================================
        # 5. Add Scores
        # =====================================================

        results = [
            self._add_scores(
                document
            )
            for document in fused
        ]

        # =====================================================
        # 6. Deduplicate
        # =====================================================

        results = self._deduplicate(
            results
        )

        # =====================================================
        # 7. Minimum Relevance
        # =====================================================

        results = [
            document
            for document in results
            if document.get(
                "hybrid_score",
                0.0,
            ) >= self.minimum_score
        ]

        # =====================================================
        # 8. Final Ranking
        # =====================================================

        results.sort(
            key=lambda document: (
                document.get(
                    "hybrid_score",
                    0.0,
                ),
                document.get(
                    "bm25_normalized",
                    0.0,
                ),
                document.get(
                    "vector_score",
                    0.0,
                ),
                document.get(
                    "rrf_score",
                    0.0,
                ),
            ),
            reverse=True,
        )

        results = results[:limit]

        logger.info(
            (
                "Hybrid search completed | "
                "dense=%d | bm25=%d | final=%d"
            ),
            len(vector_results),
            len(bm25_results),
            len(results),
        )

        # Helpful diagnostics for exact-term retrieval.
        if results:

            logger.info(
                "Top hybrid result | "
                "chunk_id=%s | document_id=%s | "
                "filename=%s | vector=%.4f | bm25=%.4f | "
                "hybrid=%.4f",
                results[0].get("chunk_id"),
                results[0].get("document_id"),
                results[0].get("filename"),
                self._float(
                    results[0].get(
                        "vector_score"
                    )
                ),
                self._float(
                    results[0].get(
                        "bm25_normalized"
                    )
                ),
                self._float(
                    results[0].get(
                        "hybrid_score"
                    )
                ),
            )

        return results

    # =========================================================
    # BM25 Corpus
    # =========================================================

    def _load_bm25_documents(
        self,
        *,
        filters: dict[str, Any] | None,
        limit: int,
    ) -> list[dict[str, Any]]:
        """
        Load document chunks directly from PostgreSQL.

        BM25 must have an independent corpus.

        We intentionally do NOT use vector_results here.

        Otherwise:

            Qdrant
              ↓
            limited candidates
              ↓
            BM25

        would still fail for exact terms that Qdrant misses.
        """

        try:

            document_ids = (
                self._extract_document_ids(
                    filters
                )
            )

            database_chunks = (
                self.document_chunk_repository
                .get_searchable_chunks(
                    document_ids=document_ids,
                    limit=max(
                        limit,
                        5000,
                    ),
                )
            )

        except Exception:

            logger.exception(
                "Failed to load PostgreSQL document chunks "
                "for BM25 retrieval."
            )

            return []

        documents: list[dict[str, Any]] = []

        for chunk in database_chunks:

            metadata = (
                chunk.chunk_metadata
                if isinstance(
                    chunk.chunk_metadata,
                    dict,
                )
                else {}
            )

            page_number = metadata.get(
                "page_number"
            )

            # Some older indexed chunks may have page
            # information under another key.
            if page_number is None:
                page_number = metadata.get(
                    "page"
                )

            document = {
                "chunk_id": chunk.id,
                "document_id": chunk.document_id,
                "chunk_index": chunk.chunk_index,
                "text": chunk.text,
                "page_number": page_number,
                "metadata": metadata,
            }

            # -------------------------------------------------
            # Add optional metadata fields for BM25.
            # These improve exact filename/title searches.
            # -------------------------------------------------

            document_title = metadata.get(
                "title"
            )

            filename = metadata.get(
                "filename"
            )

            if document_title:
                document["title"] = str(
                    document_title
                )

            if filename:
                document["filename"] = str(
                    filename
                )

            documents.append(
                document
            )

        return documents

    @staticmethod
    def _extract_document_ids(
        filters: dict[str, Any] | None,
    ) -> list[int] | None:
        """
        Extract document IDs from retrieval filters.

        Supports:

            {"document_id": 47}

        and:

            {"document_id": [47, 48]}
        """

        if not filters:
            return None

        value = filters.get(
            "document_id"
        )

        if value is None:
            return None

        if isinstance(
            value,
            (list, tuple, set),
        ):

            result: list[int] = []

            for item in value:

                try:
                    result.append(
                        int(item)
                    )
                except (
                    TypeError,
                    ValueError,
                ):
                    continue

            return result or None

        try:
            return [
                int(value)
            ]

        except (
            TypeError,
            ValueError,
        ):
            return None

    # =========================================================
    # Score
    # =========================================================

    def _add_scores(
        self,
        document: dict[str, Any],
    ) -> dict[str, Any]:
        """
        Combine dense, lexical and RRF signals.
        """

        result = document.copy()

        vector_score = self._float(
            result.get(
                "vector_score"
            )
        )

        bm25_score = self._float(
            result.get(
                "bm25_normalized"
            )
        )

        rrf_score = self._float(
            result.get(
                "rrf_score"
            )
        )

        # -----------------------------------------------------
        # RRF normalization
        # -----------------------------------------------------

        max_rrf = (
            2.0
            / (
                self.rrf_k + 1
            )
        )

        rrf_normalized = (
            rrf_score / max_rrf
            if max_rrf > 0
            else 0.0
        )

        rrf_normalized = max(
            0.0,
            min(
                1.0,
                rrf_normalized,
            ),
        )

        # -----------------------------------------------------
        # Dense + lexical score
        # -----------------------------------------------------

        weighted_score = (
            self.vector_weight
            * vector_score
            +
            self.bm25_weight
            * bm25_score
        )

        # -----------------------------------------------------
        # Final hybrid score
        # -----------------------------------------------------

        hybrid_score = (
            0.5
            * weighted_score
            +
            0.5
            * rrf_normalized
        )

        result.update(
            {
                "vector_score": vector_score,

                "bm25_score": self._float(
                    result.get(
                        "bm25_score"
                    )
                ),

                "bm25_normalized": bm25_score,

                "rrf_score": rrf_score,

                "rrf_normalized": (
                    rrf_normalized
                ),

                "hybrid_score": (
                    hybrid_score
                ),
            }
        )

        return result

    # =========================================================
    # Deduplication
    # =========================================================

    @staticmethod
    def _deduplicate(
        documents: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        """
        Keep one result per unique chunk.
        """

        seen: set[str] = set()

        results: list[
            dict[str, Any]
        ] = []

        for document in documents:

            chunk_id = document.get(
                "chunk_id"
            )

            if chunk_id is not None:

                key = (
                    f"chunk:{chunk_id}"
                )

            else:

                key = "|".join(
                    str(
                        document.get(
                            field,
                            "",
                        )
                    )
                    for field in (
                        "document_id",
                        "repository_id",
                        "filename",
                        "page_number",
                        "chunk_index",
                    )
                )

            if key in seen:
                continue

            seen.add(key)

            results.append(
                document
            )

        return results

    # =========================================================
    # Validation
    # =========================================================

    def _validate_weights(
        self,
    ) -> None:

        if self.vector_weight < 0:

            raise ValueError(
                "VECTOR_WEIGHT cannot "
                "be negative."
            )

        if self.bm25_weight < 0:

            raise ValueError(
                "BM25_WEIGHT cannot "
                "be negative."
            )

        total = (
            self.vector_weight
            +
            self.bm25_weight
        )

        if total <= 0:

            raise ValueError(
                "VECTOR_WEIGHT + "
                "BM25_WEIGHT must be "
                "greater than zero."
            )

    # =========================================================
    # Utility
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