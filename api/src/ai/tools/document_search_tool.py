"""
Enterprise Document Search Tool
"""

import logging
from typing import Any

from src.ai.retrieval.context_builder import ContextBuilder
from src.ai.retrieval.hybrid_search_service import HybridSearchService
from src.ai.retrieval.reranker_service import RerankerService
from src.ai.tools.base_tool import BaseTool

from src.core.logging import get_logger

from src.core.config import settings
logger = get_logger(__name__)

MIN_DOCUMENT_RELEVANCE = settings.ai.MIN_DOCUMENT_RELEVANCE


class DocumentSearchTool(BaseTool):
    """
    Enterprise document retrieval pipeline.

    Pipeline
    --------
        Query
          │
          ▼
    Hybrid Search
          │
          ▼
      Re-ranking
          │
          ▼
    Context Builder
          │
          ▼
    Return Context + Sources
    """

    _hybrid_search = HybridSearchService()
    _reranker = RerankerService()
    _context_builder = ContextBuilder()

    def __init__(self) -> None:
        self.hybrid_search = self._hybrid_search
        self.reranker = self._reranker
        self.context_builder = self._context_builder

    @property
    def name(self) -> str:
        return "document_search"

    @property
    def description(self) -> str:
        return (
            "Search enterprise documents and return "
            "relevant context."
        )

    # ---------------------------------------------------------
    # Execute
    # ---------------------------------------------------------

    async def execute(
        self,
        *,
        query: str,
        document_ids: list[int] | None = None,
        limit: int = 50,
        top_k: int = 8,
    ) -> dict[str, Any]:
        """
        Execute the retrieval pipeline.
        """

        query = query.strip()
        logger.info(
            "Searching documents for query: %s",
            query,
        )

        if not query:
            return self._empty_result()

        filters = (
            {"document_ids": document_ids}
            if document_ids
            else None
        )

        try:

            # ---------------------------------------------
            # Hybrid Search
            # ---------------------------------------------

            logger.info(
                "Document search started | query=%s",
                query,
            )

            retrieved_chunks = self.hybrid_search.search(
                query=query,
                limit=max(limit, 50),
                filters=filters,
            )
            print("Retrieved:", len(retrieved_chunks))
            print(retrieved_chunks[:2])

            logger.info("Retrieved %d chunks", len(retrieved_chunks))

            for chunk in retrieved_chunks:
                logger.info(
                    "Doc=%s Hybrid=%.4f Vector=%.4f BM25=%.4f",
                    chunk.get("document_id"),
                    chunk.get("hybrid_score", 0),
                    chunk.get("vector_score", 0),
                    chunk.get("bm25_score", 0),
                )

            logger.info(
                "Hybrid search completed | retrieved=%d",
                len(retrieved_chunks),
            )

            logger.info("=" * 80)
            logger.info("QUERY: %s", query)
            logger.info("Retrieved %d chunks", len(retrieved_chunks))

            for i, chunk in enumerate(retrieved_chunks, start=1):
                logger.info(
                    "[%d] title=%s | hybrid=%s | vector=%s | bm25=%s | text=%s",
                    i,
                    chunk.get("title"),
                    chunk.get("hybrid_score"),
                    chunk.get("vector_score"),
                    chunk.get("bm25_score"),
                    chunk.get("text", "")[:200],
                )

            logger.info("=" * 80)

            if not retrieved_chunks:

                logger.info(
                    "No documents found for query: %s",
                    query,
                )

                return self._empty_result()

            # ---------------------------------------------
            # Re-ranking
            # ---------------------------------------------

            reranked_chunks = self.reranker.rerank(
                query=query,
                documents=retrieved_chunks,
                top_k=top_k,
            )

            print("=" * 80)
            print("RERANKED CHUNKS:", len(reranked_chunks))

            for chunk in reranked_chunks:
                print(
                    "reranker_score:",
                    chunk.get("reranker_score"),
                    "hybrid:",
                    chunk.get("hybrid_score"),
                )

            print("MIN_DOCUMENT_RELEVANCE:", MIN_DOCUMENT_RELEVANCE)
            logger.debug(
                "Reranker returned %d chunks.",
                len(reranked_chunks),
            )
            # ---------------------------------------------
            # Remove duplicates
            # ---------------------------------------------

            reranked_chunks = self._deduplicate(
                reranked_chunks
            )
            logger.debug(
                "After deduplication | chunks=%d",
                len(reranked_chunks),
            )

            # ---------------------------------------------
            # Relevance Validation
            # ---------------------------------------------

            if not reranked_chunks:

                logger.info(
                    "No relevant documents after reranking."
                )

                return self._empty_result()

            top_document = reranked_chunks[0]

            top_score = float(
                top_document.get(
                    "reranker_score",
                    top_document.get(
                        "hybrid_score",
                        0.0,
                    ),
                )
            )

            logger.info(
                "Top score %.4f (threshold %.4f)",
                top_score,
                MIN_DOCUMENT_RELEVANCE,
            )

            logger.info(
                "Top reranker score: %.4f",
                top_score,
            )

            print("TOP SCORE:", top_score)
            print("THRESHOLD:", MIN_DOCUMENT_RELEVANCE)
            
            # Reject only when the reranker finds essentially nothing.
            # The BAAI/bge-reranker-v2-m3 model produces raw scores, which
            # are often well below 0.2 even for relevant documents.

            if top_score <= 0.0:

                logger.info(
                    "No relevant repository context found. Top score %.6f",
                    top_score,
                )

                return self._empty_result()

            logger.info(
                "Using retrieved repository context. Top score %.6f",
                top_score,
            )

            # ---------------------------------------------
            # Debug Logging
            # ---------------------------------------------

            if logger.isEnabledFor(logging.DEBUG):

                logger.debug("=" * 80)
                logger.debug("Question: %s", query)
                logger.debug(
                    "Retrieved %d chunks",
                    len(reranked_chunks),
                )

                for index, chunk in enumerate(
                    reranked_chunks,
                    start=1,
                ):

                    logger.debug("-" * 80)
                    logger.debug(
                        "Rank: %d",
                        index,
                    )
                    logger.debug(
                        "Document: %s",
                        chunk.get("title"),
                    )
                    logger.debug(
                        "Page: %s",
                        chunk.get("page_number"),
                    )
                    logger.debug(
                        "Hybrid Score: %.4f",
                        chunk.get("hybrid_score", 0.0),
                    )

                    logger.debug(
                        "Reranker Score: %.4f",
                        chunk.get("reranker_score", 0.0),
                    )

            # ---------------------------------------------
            # Context Building
            # ---------------------------------------------

            context = self.context_builder.build(
                reranked_chunks
            )

            logger.info(
                "Context built | length=%d sources=%d chunks=%d",
                len(context["context"]),
                len(context["sources"]),
                len(reranked_chunks),
            )

            logger.debug(
                "Context length: %d characters",
                len(context["context"]),
            )

            logger.info(
                "Document retrieval completed successfully."
            )

            logger.info(
                "Document retrieval succeeded | context=%d sources=%d documents=%d",
                len(context["context"]),
                len(context["sources"]),
                len(reranked_chunks),
            )

            return {
                "context": context["context"],
                "sources": context["sources"],
                "documents": reranked_chunks,
                "documents_found": True,
                "retrieved_count": len(retrieved_chunks),
                "returned_count": len(reranked_chunks),
            }
        
        
            

        except Exception:

            logger.exception(
                "Document retrieval failed."
            )

            raise

    # ---------------------------------------------------------
    # Helpers
    # ---------------------------------------------------------

    @staticmethod
    def _empty_result() -> dict[str, Any]:

        return {
            "context": "",
            "sources": [],
            "documents": [],
            "documents_found": False,
            "retrieved_count": 0,
            "returned_count": 0,
        }

    @staticmethod
    def _deduplicate(
        chunks: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        """
        Remove duplicate chunks while preserving order.
        """

        seen = set()
        results = []

        for chunk in chunks:

            key = (
                chunk.get("document_id"),
                chunk.get("page_number"),
                chunk.get("chunk_index"),
            )

            if key in seen:
                continue

            seen.add(key)
            results.append(chunk)

        return results