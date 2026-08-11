"""
Generic Enterprise Hybrid Retrieval Service.

Supports two knowledge sources:

1. Uploaded documents
   - Qdrant semantic retrieval
   - PostgreSQL DocumentChunk BM25 retrieval

2. Uploaded repositories
   - Qdrant semantic retrieval
   - Repository-scoped filtering
   - Repository CodeChunk payloads

Repository CodeChunks are indexed into Qdrant by
RepositoryIndexService.

Important:
- Document BM25 remains PostgreSQL based.
- Repository BM25 is NOT incorrectly routed through
  DocumentChunkRepository.
- Repository retrieval is scoped by repository_id.
- Repository payload metadata is preserved.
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

    Document retrieval:

        Query
          |
          +---- Qdrant
          |
          +---- PostgreSQL DocumentChunk
                     |
                    BM25
          |
          +---- RRF
          |
          +---- Final ranking

    Repository retrieval:

        Query
          |
          +---- Qdrant
                 |
          repository_id filter
                 |
             CodeChunk
                 |
                RRF
                 |
          Final repository results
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
        # Uploaded document chunks
        #
        # IMPORTANT:
        # This repository is ONLY used for document retrieval.
        # Repository CodeChunks are not stored here.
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
            "vector_weight=%.2f | "
            "bm25_weight=%.2f | "
            "candidate_limit=%d | "
            "minimum_score=%.4f",
            self.vector_weight,
            self.bm25_weight,
            self.candidate_limit,
            self.minimum_score,
        )

    # =========================================================
    # PUBLIC API
    # =========================================================

    def search(
        self,
        *,
        query: str,
        limit: int = DEFAULT_LIMIT,
        filters: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        """
        Execute hybrid retrieval.

        Document search:
            Qdrant + PostgreSQL BM25 + RRF

        Repository search:
            Qdrant repository-scoped retrieval

        Supported filters:

            {
                "document_id": 123
            }

        or:

            {
                "document_id": [123, 124]
            }

        or:

            {
                "repository_id": "uuid"
            }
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

        repository_id = self._extract_repository_id(
            filters
        )

        document_ids = self._extract_document_ids(
            filters
        )

        knowledge_type = self._extract_knowledge_type(filters)

        # ---------------------------------------------------------
        # MEDIA / IMAGE REQUESTS
        # ---------------------------------------------------------
        # Image understanding is handled by the vision pipeline.
        # Do not send media-only requests through document/repository
        # hybrid retrieval. This prevents image questions from
        # producing irrelevant DocumentChunk searches.
        if knowledge_type == "media":
            logger.info(
                "Media-only hybrid search skipped | "
                "query=%r | document_ids=%s | repository_id=%s",
                query,
                document_ids,
                repository_id,
            )
            return []

        logger.info(
            "Hybrid search started | "
            "query=%r | "
            "limit=%d | "
            "candidates=%d | "
            "repository_id=%s | "
            "document_ids=%s",
            query,
            limit,
            candidate_limit,
            repository_id,
            document_ids,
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

            vector_filters = self._build_vector_filters(
                filters=filters,
                repository_id=repository_id,
            )

            vector_results = (
                self.vector_store.search_vectors(
                    embedding=embedding,
                    limit=candidate_limit,
                    score_threshold=self.vector_threshold,
                    filters=vector_filters,
                )
                or []
            )

        except Exception:

            logger.exception(
                "Dense retrieval failed."
            )

            vector_results = []

        # Normalize repository Qdrant results.

        if repository_id:
            vector_results = [
                self._normalize_repository_result(
                    result=result,
                    repository_id=repository_id,
                )
                for result in vector_results
            ]

            # Defense in depth: Qdrant must never leak another repository.
            vector_results = [
                result
                for result in vector_results
                if str(result.get("repository_id", "")) == repository_id
                and str(result.get("source_type", "repository")) == "repository"
                and bool(result.get("text"))
            ]

        logger.info(
            "Dense candidates=%d | repository=%s",
            len(vector_results),
            bool(repository_id),
        )

        # =====================================================
        # 2. BM25 Retrieval
        # =====================================================

        bm25_results: list[dict[str, Any]] = []

        # -----------------------------------------------------
        # IMPORTANT
        #
        # Repository CodeChunks do not live in DocumentChunk.
        #
        # Therefore DO NOT execute:
        #
        # DocumentChunkRepository(
        #     repository_id=...
        # )
        #
        # for repository searches.
        #
        # Repository search is handled by Qdrant above.
        # -----------------------------------------------------

        if repository_id:

            logger.info(
                "Repository search detected | "
                "repository_id=%s | "
                "loading repository BM25 corpus.",
                repository_id,
            )

            try:
                repository_documents = (
                    self.vector_store.scroll(
                        filters={
                            "repository_id": repository_id,
                            "source_type": "repository",
                        },
                        limit=candidate_limit,
                    )
                    or []
                )

                repository_documents = [
                    self._normalize_repository_result(
                        result=document,
                        repository_id=repository_id,
                    )
                    for document in repository_documents
                ]

                repository_documents = [
                    document
                    for document in repository_documents
                    if str(document.get("repository_id", "")) == repository_id
                    and str(document.get("source_type", "repository")) == "repository"
                    and bool(document.get("text"))
                ]

                logger.info(
                    "Repository BM25 corpus loaded | "
                    "repository_id=%s | candidates=%d",
                    repository_id,
                    len(repository_documents),
                )

                if repository_documents:

                    bm25_results = (
                        self.bm25_service.search(
                            query=query,
                            documents=repository_documents,
                            limit=candidate_limit,
                        )
                        or []
                    )

                    # Some BM25 implementations return copied/scored objects.
                    # Re-apply the repository boundary after BM25.
                    bm25_results = [
                        self._normalize_repository_result(
                            result=result,
                            repository_id=repository_id,
                        )
                        for result in bm25_results
                    ]
                    bm25_results = [
                        result
                        for result in bm25_results
                        if str(result.get("repository_id", "")) == repository_id
                        and str(result.get("source_type", "repository")) == "repository"
                        and bool(result.get("text"))
                    ]

            except Exception:

                logger.exception(
                    "Repository BM25 retrieval failed | "
                    "repository_id=%s",
                    repository_id,
                )

                bm25_results = []

        else:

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

                    bm25_results = []

        logger.info(
            "BM25 candidates=%d",
            len(bm25_results),
        )

        # =====================================================
        # 3. No Candidates
        # =====================================================

        if (
            not vector_results
            and not bm25_results
        ):

            logger.info(
                "No hybrid candidates found | "
                "query=%r | repository_id=%s",
                query,
                repository_id,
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

            # -------------------------------------------------
            # Safe fallback
            # -------------------------------------------------

            fused = (
                vector_results
                if repository_id
                else (
                    bm25_results
                    if bm25_results
                    else vector_results
                )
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

        if repository_id:
            results = [
                document
                for document in results
                if str(document.get("repository_id", "")) == repository_id
                and str(document.get("source_type", "repository")) == "repository"
                and bool(document.get("text"))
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

        # -----------------------------------------------------
        # Repository fallback:
        #
        # If Qdrant returned valid repository results but their
        # hybrid score is below the generic threshold, retain
        # the top repository candidates rather than returning
        # nothing.
        # -----------------------------------------------------

        if (
            repository_id
            and not results
            and vector_results
        ):

            logger.info(
                "Repository results were below minimum "
                "hybrid score. Retaining top vector results."
            )

            results = [
                self._add_scores(
                    result
                )
                for result in vector_results[:limit]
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
            "Hybrid search completed | "
            "dense=%d | "
            "bm25=%d | "
            "final=%d | "
            "repository=%s",
            len(vector_results),
            len(bm25_results),
            len(results),
            bool(repository_id),
        )

        # =====================================================
        # Diagnostics
        # =====================================================

        if results:

            top = results[0]

            logger.info(
                "Top hybrid result | "
                "chunk_id=%s | "
                "document_id=%s | "
                "repository_id=%s | "
                "file_path=%s | "
                "filename=%s | "
                "vector=%.4f | "
                "bm25=%.4f | "
                "hybrid=%.4f",
                top.get("chunk_id"),
                top.get("document_id"),
                top.get("repository_id"),
                top.get("file_path"),
                top.get("filename"),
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
            )

        return results

    # =========================================================
    # VECTOR FILTERS
    # =========================================================

    @staticmethod
    def _build_vector_filters(
        *,
        filters: dict[str, Any] | None,
        repository_id: str | None,
    ) -> dict[str, Any] | None:
        """
        Build safe Qdrant filters.

        Repository searches explicitly preserve:
            repository_id

        and:
            source_type = repository

        This prevents repository queries from accidentally
        mixing with uploaded document vectors.
        """

        if repository_id:

            return {
                "repository_id": repository_id,
                "source_type": "repository",
            }

        if not filters:
            return None

        return dict(filters)

    # =========================================================
    # REPOSITORY RESULT NORMALIZATION
    # =========================================================

    @staticmethod
    def _normalize_repository_result(
        *,
        result: dict[str, Any],
        repository_id: str,
    ) -> dict[str, Any]:
        """
        Normalize Qdrant repository payloads.

        RepositoryIndexService stores:

            repository_id
            chunk_id
            file_path
            filename
            language
            chunk_type
            title
            text
            metadata

        Preserve all of those fields.
        """

        if not isinstance(
            result,
            dict,
        ):
            return {}

        normalized = dict(
            result
        )

        payload = normalized.get(
            "payload"
        )

        if isinstance(
            payload,
            dict,
        ):

            # -------------------------------------------------
            # Preserve payload fields.
            # -------------------------------------------------

            for key, value in payload.items():

                if key not in normalized:
                    normalized[key] = value

            normalized_payload = dict(
                payload
            )

        else:

            normalized_payload = {}

        # -----------------------------------------------------
        # Repository identity
        # -----------------------------------------------------

        normalized["source_type"] = (
            normalized.get(
                "source_type"
            )
            or normalized_payload.get(
                "source_type"
            )
            or "repository"
        )

        normalized["repository_id"] = str(
            normalized.get(
                "repository_id"
            )
            or normalized_payload.get(
                "repository_id"
            )
            or repository_id
        )

        # -----------------------------------------------------
        # Chunk identity
        # -----------------------------------------------------

        chunk_id = (
            normalized.get(
                "chunk_id"
            )
            or normalized_payload.get(
                "chunk_id"
            )
            or normalized.get(
                "id"
            )
        )

        if chunk_id is not None:
            normalized["chunk_id"] = str(
                chunk_id
            )

        # -----------------------------------------------------
        # Source file
        # -----------------------------------------------------

        file_path = (
            normalized.get(
                "file_path"
            )
            or normalized_payload.get(
                "file_path"
            )
        )

        if file_path:
            normalized["file_path"] = str(
                file_path
            )

        filename = (
            normalized.get(
                "filename"
            )
            or normalized_payload.get(
                "filename"
            )
        )

        if filename:
            normalized["filename"] = str(
                filename
            )

        # -----------------------------------------------------
        # Content
        # -----------------------------------------------------

        text = (
            normalized.get(
                "text"
            )
            or normalized.get(
                "content"
            )
            or normalized_payload.get(
                "text"
            )
            or normalized_payload.get(
                "content"
            )
        )

        if text is not None:
            normalized["text"] = str(
                text
            )

        # -----------------------------------------------------
        # Metadata
        # -----------------------------------------------------

        metadata = (
            normalized.get(
                "metadata"
            )
            or normalized_payload.get(
                "metadata"
            )
        )

        if isinstance(
            metadata,
            dict,
        ):
            normalized["metadata"] = metadata

        # -----------------------------------------------------
        # Code metadata
        # -----------------------------------------------------

        for field in (
            "language",
            "extension",
            "chunk_type",
            "title",
            "module_name",
            "class_name",
            "function_name",
            "api_path",
            "http_method",
            "framework",
            "parser",
            "decorators",
            "base_classes",
            "methods",
            "attributes",
            "arguments",
            "return_type",
            "is_async",
            "is_method",
            "imports",
            "classes",
            "functions",
            "apis",
        ):

            if (
                field not in normalized
                and field in normalized_payload
            ):

                normalized[field] = (
                    normalized_payload[field]
                )

        return normalized

    # =========================================================
    # BM25 DOCUMENT CORPUS
    # =========================================================

    def _load_bm25_documents(
        self,
        *,
        filters: dict[str, Any] | None,
        limit: int,
    ) -> list[dict[str, Any]]:
        """
        Load uploaded document chunks from PostgreSQL.

        IMPORTANT:

        This method is intentionally document-only.

        Repository CodeChunks are NOT loaded here because
        RepositoryIndexService stores repository chunks in
        Qdrant rather than DocumentChunk.
        """

        try:

            document_ids = (
                self._extract_document_ids(
                    filters
                )
            )

            # -------------------------------------------------
            # Never use repository_id against DocumentChunk.
            # -------------------------------------------------

            if self._extract_repository_id(
                filters
            ):

                logger.info(
                    "Repository filter detected. "
                    "Document BM25 corpus disabled."
                )

                return []

            logger.info(
                "Loading document BM25 corpus | "
                "document_ids=%s | "
                "limit=%d",
                document_ids,
                limit,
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
                "Failed to load PostgreSQL "
                "document chunks for BM25 retrieval."
            )

            return []

        documents: list[
            dict[str, Any]
        ] = []

        # -----------------------------------------------------
        # Convert database chunks
        # -----------------------------------------------------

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

            if page_number is None:

                page_number = metadata.get(
                    "page"
                )

            document: dict[str, Any] = {
                "chunk_id": str(
                    chunk.id
                ),
                "document_id": chunk.document_id,
                "chunk_index": chunk.chunk_index,
                "text": chunk.text,
                "page_number": page_number,
                "metadata": metadata,
                "source_type": "document",
            }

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

        logger.info(
            "Document BM25 corpus loaded | "
            "documents=%d",
            len(documents),
        )

        return documents

    # =========================================================
    # DOCUMENT IDS
    # =========================================================

    @staticmethod
    def _extract_document_ids(
        filters: dict[str, Any] | None,
    ) -> list[int] | None:
        """
        Extract document IDs.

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
    # KNOWLEDGE TYPE
    # =========================================================

    @staticmethod
    def _extract_knowledge_type(
        filters: dict[str, Any] | None,
    ) -> str | None:
        """
        Extract the requested knowledge type.

        Supported values are intentionally generic. The current
        retrieval layer treats ``media`` as a vision-only scope;
        document/file retrieval remains handled by hybrid search.
        """

        if not filters:
            return None

        value = filters.get("knowledge_type")

        if value is None:
            return None

        normalized = str(value).strip().lower()

        return normalized or None

    # =========================================================
    # REPOSITORY ID
    # =========================================================

    @staticmethod
    def _extract_repository_id(
        filters: dict[str, Any] | None,
    ) -> str | None:
        """
        Extract repository ID.

        Expected:

            {
                "repository_id": "uuid"
            }
        """

        if not filters:
            return None

        value = filters.get(
            "repository_id"
        )

        if value is None:
            return None

        if isinstance(
            value,
            (list, tuple, set),
        ):

            if not value:
                return None

            value = next(
                iter(value),
                None,
            )

        if value is None:
            return None

        normalized = str(
            value
        ).strip()

        return normalized or None

    # =========================================================
    # SCORE
    # =========================================================

    def _add_scores(
        self,
        document: dict[str, Any],
    ) -> dict[str, Any]:
        """
        Combine dense, lexical and RRF signals.
        """

        result = dict(
            document
        )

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
        # Weighted score
        # -----------------------------------------------------

        weighted_score = (
            self.vector_weight
            * vector_score
            +
            self.bm25_weight
            * bm25_score
        )

        # -----------------------------------------------------
        # Final score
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
    # DEDUPLICATION
    # =========================================================

    @staticmethod
    def _deduplicate(
        documents: list[
            dict[str, Any]
        ],
    ) -> list[
        dict[str, Any]
    ]:
        """
        Keep one result per unique chunk.

        Repository chunks use chunk_id.

        Document chunks also use chunk_id.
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

                source_type = str(
                    document.get(
                        "source_type",
                        "",
                    )
                )

                key = (
                    f"{source_type}:"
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
                        "source_type",
                        "document_id",
                        "repository_id",
                        "filename",
                        "file_path",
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
    # VALIDATION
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
    # UTILITY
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