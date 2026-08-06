from __future__ import annotations

from typing import Any

from src.ai.embeddings.embedding_service import EmbeddingService
from src.ai.retrieval.bm25_service import BM25Service
from src.ai.vectorstores.qdrant_service import QdrantService
from src.core.config import settings
from src.core.logging import get_logger

logger = get_logger(__name__)


class HybridSearchService:
    """
    Enterprise Hybrid Search Service.

    Pipeline
    --------
    Query
        ↓
    Query Embedding
        ↓
    Vector Search
        ↓
    BM25 Ranking
        ↓
    Hybrid Score Fusion
        ↓
    Duplicate Removal
        ↓
    Minimum Score Filter
        ↓
    Final Ranking
    """

    def __init__(self) -> None:
        self.embedding_service = EmbeddingService()
        print("\nCreating QdrantService...")
        self.vector_store = QdrantService()
        print("QdrantService created.")
        self.bm25_service = BM25Service()

        self.vector_weight = settings.ai.VECTOR_WEIGHT
        self.bm25_weight = settings.ai.BM25_WEIGHT
        self.minimum_score = settings.ai.MIN_HYBRID_SCORE

    def search(
        self,
        *,
        query: str,
        limit: int = 20,
        filters: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        """
        Execute enterprise hybrid retrieval.

        Supported filters:
            document_ids
            repository_id
            drive_file_id
            knowledge_type
            file_type
            extension
            uploaded_by

        Future:
            sql_database_id
            report_id
            datasource_id
        """
        """
        Execute hybrid retrieval using vector similarity and BM25.
        """

        logger.info(
            "Hybrid search started | query=%s",
            query,
        )

        query_embedding = self._embed_query(query)

        vector_results = self._vector_search(
            embedding=query_embedding,
            limit=limit,
            filters=filters,
        )
        
        logger.info(
            "Vector search returned %d candidates.",
            len(vector_results),
        )

        if filters:
            logger.info(
                "Applied filters: %s",
                filters,
            )

        if not vector_results:
            logger.info("No vector search results found.")
            return []

        bm25_results = self._bm25_search(
            query=query,
            documents=vector_results,
            limit=max(limit * 5, 50),
        )

        merged_results = self._merge_scores(
            query=query,
            results=bm25_results,
        )

        unique_results = self._remove_duplicate_chunks(
            merged_results,
        )

        filtered_results = self._filter_results(
            unique_results,
        )

        ranked_results = self._rank_results(
            filtered_results,
        )

        logger.info(
            "Hybrid search completed | returned=%d",
            min(limit, len(ranked_results)),
        )
        
        knowledge_stats: dict[str, int] = {}

        for item in ranked_results:

            knowledge = item.get(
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
            "Knowledge distribution: %s",
            knowledge_stats,
        )

        return ranked_results[:limit]

    def _embed_query(
        self,
        query: str,
    ) -> list[float]:
        """
        Generate query embedding.
        """

        embedding = self.embedding_service.embed_text(
            query,
        )

        logger.debug(
            "Query embedding generated.",
        )

        return embedding

    def _vector_search(
        self,
        *,
        embedding: list[float],
        limit: int,
        filters: dict[str, Any] | None,
    ) -> list[dict[str, Any]]:
        """
        Execute vector similarity search.
        """

        candidate_limit = max(limit * 5, 50)

        print("\n========== VECTOR SEARCH ==========")
        print("Limit:", candidate_limit)
        print("Filters:", filters)

        results = self.vector_store.search_vectors(
            embedding=embedding,
            limit=candidate_limit,
            filters=filters,
        )

        print("Vector Results:", len(results))
        print("===================================\n")

        logger.debug(
            "Vector search returned %d candidates.",
            len(results),
        )

        return results

    def _bm25_search(
        self,
        *,
        query: str,
        documents: list[dict[str, Any]],
        limit: int,
    ) -> list[dict[str, Any]]:
        """
        Execute BM25 ranking.
        """

        results = self.bm25_service.search(
            query=query,
            documents=documents,
            limit=limit,
        )

        logger.debug(
            "BM25 ranking returned %d results.",
            len(results),
        )

        return results

    def _merge_scores(
        self,
        *,
        query: str,
        results: list[dict[str, Any]],
    ):
        """
        Compute hybrid score.
        """

        merged: list[dict[str, Any]] = []

        for item in results:

            vector_score = float(
                item.get("vector_score", 0.0),
            )

            bm25_score = float(
                item.get("bm25_normalized", 0.0),
            )

            hybrid_score = self._compute_hybrid_score(
                vector_score=vector_score,
                bm25_score=bm25_score,
            )

            filename = (
                item.get("filename")
                or ""
            ).lower()

            title = (
                item.get("title")
                or ""
            ).lower()

            knowledge_type = item.get(
                "knowledge_type",
                "document",
            )

            extension = (
                item.get("extension")
                or ""
            ).lower()

            query_words = {
                word.lower()
                for word in query.split()
                if word.strip()
            }

            filename_words = {
                word
                for word in filename.replace(".", "_").split("_")
                if word
            }

            title_words = {
                word
                for word in title.replace(".", "_").split("_")
                if word
            }

            filename_matches = len(
                query_words.intersection(filename_words)
            )

            title_matches = len(
                query_words.intersection(title_words)
            )

            # -----------------------------------------
            # Filename / Title bonus
            # -----------------------------------------

            hybrid_score += min(
                filename_matches * 0.15,
                0.45,
            )

            hybrid_score += min(
                title_matches * 0.10,
                0.30,
            )

            # -----------------------------------------
            # Image bonus
            # -----------------------------------------

            if knowledge_type == "image":

                searchable_text = " ".join(
                    filter(
                        None,
                        [
                            item.get("image_summary"),
                            item.get("caption"),
                            item.get("ocr_text"),
                            item.get("text"),
                        ],
                    )
                ).lower()

                matched = sum(
                    1
                    for word in query_words
                    if word in searchable_text
                )

                hybrid_score += min(
                    matched * 0.05,
                    0.25,
                )
            # -----------------------------------------
            # Repository bonus
            # -----------------------------------------

            if knowledge_type == "repository":

                hybrid_score += 0.05
                
            # -----------------------------------------
            # Document bonus
            # -----------------------------------------

            if knowledge_type == "document":

                hybrid_score += 0.02
            
            # -----------------------------------------
            # Office document bonus
            # -----------------------------------------

            if extension in {
                "pdf",
                "docx",
                "pptx",
                "xlsx",
            }:
                hybrid_score += 0.02

            result = item.copy()

            result["vector_score"] = vector_score
            result["bm25_score"] = bm25_score
            result["hybrid_score"] = hybrid_score

            merged.append(result)

        return merged

    def _compute_hybrid_score(
        self,
        *,
        vector_score: float,
        bm25_score: float,
    ) -> float:
        """
        Compute weighted hybrid score.
        """

        return (
            self.vector_weight * vector_score
            + self.bm25_weight * bm25_score
        )

    def _remove_duplicate_chunks(
        self,
        results: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        """
        Keep the highest scoring result for each chunk.
        """

        unique_chunks: dict[Any, dict[str, Any]] = {}

        for item in results:

            chunk_id = item.get("chunk_id")

            if chunk_id is None:
                continue

            existing = unique_chunks.get(chunk_id)

            if (
                existing is None
                or item["hybrid_score"] > existing["hybrid_score"]
            ):
                unique_chunks[chunk_id] = item

        return list(unique_chunks.values())

    def _filter_results(
        self,
        results: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        """
        Remove low-confidence results.
        """

        return [
            item
            for item in results
            if item["hybrid_score"] >= self.minimum_score
        ]

    def _rank_results(
        self,
        results: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        """
        Rank by hybrid score.
        """

        return sorted(
            results,
            key=lambda item: item["hybrid_score"],
            reverse=True,
        )