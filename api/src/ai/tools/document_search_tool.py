"""
Enterprise Document Search Tool
"""
import time
import logging
from typing import Any

from src.ai.retrieval.context_builder import ContextBuilder
from src.ai.retrieval.hybrid_search_service import HybridSearchService
from src.ai.retrieval.reranker_service import RerankerService
from src.ai.tools.base_tool import BaseTool

from src.core.logging import get_logger

from src.core.config import settings
logger = get_logger(__name__)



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

    MIN_DOCUMENT_RELEVANCE = settings.ai.MIN_DOCUMENT_RELEVANCE
    DEFAULT_RETRIEVAL_LIMIT = 50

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
            "Search documents, OCR images, Google Drive files, "
            "repositories and future knowledge sources using "
            "hybrid semantic retrieval."
        )

    # ---------------------------------------------------------
    # Execute
    # ---------------------------------------------------------

    async def execute(
        self,
        *,
        query: str,
        document_ids: list[int] | None = None,
        repository_id: str | None = None,
        knowledge_type: str | list[str] | None = None,
        filename: str | None = None,
        limit: int = 50,
        top_k: int = 8,
    ):
        """
        Execute the retrieval pipeline.
        """

        query = (query or "").strip()

        if not query:
            logger.warning("Empty search query.")
            return self._empty_result()

        logger.info(
            "Searching documents for query: %s",
            query,
        )

        started = time.perf_counter()
        
        print("\n==============================")
        print("DOCUMENT SEARCH TOOL")
        print("Query:", query)
        print("Document IDs:", document_ids)
        print("Repository ID:", repository_id)
        print("==============================")

        filters: dict[str, Any] = {}

        if document_ids:
            filters["document_ids"] = document_ids

        if repository_id:
            filters["repository_id"] = repository_id

        if knowledge_type:
            filters["knowledge_type"] = knowledge_type
        
        if filename:

            filename = filename.strip()

            if filename:
                filters["filename"] = filename

        if not filters:
            filters = None

        try:

            # ---------------------------------------------
            # Hybrid Search
            # ---------------------------------------------

            logger.info(
                "Document search started | query=%s",
                query,
            )

            print("\nFilters:")
            print(filters)

            retrieved_chunks = self.hybrid_search.search(
                query=query,
                limit=max(
                    limit,
                    self.DEFAULT_RETRIEVAL_LIMIT,
                ),
                filters=filters,
            )
            
            # ---------------------------------------------
            # Improve image ranking
            # ---------------------------------------------

            query_lower = query.lower()

            for chunk in retrieved_chunks:

                if chunk.get("knowledge_type") != "image":
                    continue

                searchable_text = " ".join(
                    filter(
                        None,
                        [
                            chunk.get("image_summary"),
                            chunk.get("ocr_text"),
                            chunk.get("caption"),
                            chunk.get("text"),
                            chunk.get("title"),
                            chunk.get("filename"),
                        ],
                    )
                ).lower()

                matches = sum(
                    1
                    for word in query_lower.split()
                    if word in searchable_text
                )

                if matches:
                    chunk["hybrid_score"] = (
                        chunk.get("hybrid_score", 0)
                        + min(matches * 0.08, 0.30)
                    )
            
            print("\nRetrieved:", len(retrieved_chunks))

            for i, chunk in enumerate(retrieved_chunks[:5]):
                print(f"\nChunk {i+1}")
                print("Document:", chunk.get("document_id"))
                print("Filename:", chunk.get("filename"))
                print("Repository:", chunk.get("repository_id"))
                print("Hybrid:", chunk.get("hybrid_score"))
                print("Vector:", chunk.get("vector_score"))
                print("BM25:", chunk.get("bm25_score"))
            
            knowledge_types: dict[str, int] = {}
            
            file_types: dict[str, int] = {}

            extensions: dict[str, int] = {}
            repositories: dict[str, int] = {}
            drive_files = 0
            image_files = 0
            document_files = 0

            for chunk in retrieved_chunks:

                chunk_knowledge_type = chunk.get(
                    "knowledge_type",
                    "document",
                )

                knowledge_types[chunk_knowledge_type] = (
                    knowledge_types.get(
                        chunk_knowledge_type,
                        0,
                    )
                    + 1
                )

                file_type = (
                    chunk.get("file_type")
                    or "unknown"
                )

                file_types[file_type] = (
                    file_types.get(
                        file_type,
                        0,
                    )
                    + 1
                )

                extension = (
                    chunk.get("extension")
                    or "unknown"
                )

                extensions[extension] = (
                    extensions.get(
                        extension,
                        0,
                    )
                    + 1
                )

                repository = chunk.get("repository_id")

                if repository:
                    repositories[repository] = (
                        repositories.get(repository, 0) + 1
                    )

                if chunk.get("drive_file_id"):
                    drive_files += 1

                if chunk_knowledge_type == "image":
                    image_files += 1
                else:
                    document_files += 1

            logger.info(
                "Knowledge Types : %s",
                knowledge_types,
            )

            logger.info(
                "File Types : %s",
                file_types,
            )

            logger.info(
                "Extensions : %s",
                extensions,
            )
            
            logger.info(
                "Repository Results : %d",
                len(repositories),
            )

            logger.info(
                "Google Drive Results : %d",
                drive_files,
            )

            logger.info(
                "Image Results : %d",
                image_files,
            )

            logger.info(
                "Document Results : %d",
                document_files,
            )
            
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
                    "[%d] [%s] %s | hybrid=%.4f | reranker=%.4f",
                    i,
                    chunk.get(
                        "knowledge_type",
                        "document",
                    ),
                    chunk.get("title"),
                    chunk.get(
                        "hybrid_score",
                        0,
                    ),
                    chunk.get(
                        "reranker_score",
                        0,
                    ),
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
            
            reranked_chunks.sort(
                key=lambda item: (
                    item.get("reranker_score")
                    or item.get("hybrid_score")
                    or 0.0
                ),
                reverse=True,
            )
            
            print("\nRERANK RESULTS")

            for chunk in reranked_chunks:
                print(
                    chunk.get("filename"),
                    chunk.get("reranker_score")
                )
            
            
            logger.info("=" * 80)

            logger.info("RERANK RESULTS")

            for chunk in reranked_chunks:

                logger.info(
                    "%s | %.4f",
                    chunk.get("filename"),
                    chunk.get("reranker_score", 0),
                )

            logger.info("=" * 80)
            
            
            logger.debug(
                "Reranker returned %d chunks.",
                len(reranked_chunks),
            )
            # ---------------------------------------------
            # Remove duplicates
            # ---------------------------------------------
            
            is_image_search = False

            if isinstance(
                knowledge_type,
                str,
            ):
                is_image_search = (
                    knowledge_type == "image"
                )

            elif isinstance(
                knowledge_type,
                list,
            ):
                is_image_search = (
                    "image" in knowledge_type
                )

            if is_image_search:

                threshold = 0.10

            else:

                threshold = (
                    self.MIN_DOCUMENT_RELEVANCE
                    or 0.25
                )

            reranked_chunks = self._deduplicate(
                reranked_chunks
            )
            print("\nThreshold:", threshold)
            reranked_chunks = [
                chunk
                for chunk in reranked_chunks
                if chunk.get(
                    "reranker_score",
                    chunk.get("hybrid_score", 0),
                ) >= threshold
            ]

            logger.info(
                "Relevant chunks after filtering: %d",
                len(reranked_chunks),
            )

            if not reranked_chunks:
                return self._empty_result()
            logger.debug(
                "After deduplication | chunks=%d",
                len(reranked_chunks),
            )

            # ---------------------------------------------
            # Relevance Validation
            # ---------------------------------------------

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
                threshold,
            )

            logger.info(
                "Top reranker score: %.4f",
                top_score,
            )

            
            # Reject only when the reranker finds essentially nothing.
            # The BAAI/bge-reranker-v2-m3 model produces raw scores, which
            # are often well below 0.2 even for relevant documents.

            if top_score < threshold:

                logger.info(
                    "Rejected retrieved context."
                )

                logger.info(
                    "Top score %.4f below threshold %.4f",
                    top_score,
                    threshold,
                )

                return self._empty_result()

            logger.info(
                "Accepted retrieved context."
            )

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
                logger.info(
                    "Retrieved %d chunks from hybrid search",
                    len(retrieved_chunks),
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
            reranked_chunks.sort(
                key=lambda item: (
                    item.get("reranker_score")
                    or item.get("hybrid_score")
                    or 0.0
                ),
                reverse=True,
            )

            context = self.context_builder.build(
                reranked_chunks
            )
            logger.info(
                "Context Preview:\n%s",
                context["context"][:1000],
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
            
            logger.info(
                "Image Chunks : %d",
                knowledge_types.get(
                    "image",
                    0,
                ),
            )

            logger.info(
                "Document Chunks : %d",
                knowledge_types.get(
                    "document",
                    0,
                ),
            )
            
            logger.info(
                "Document search completed in %.2f ms",
                (time.perf_counter() - started) * 1000,
            )

            return {
                "context": context["context"],
                "sources": context["sources"],
                "documents": reranked_chunks,
                "documents_found": bool(context["context"].strip()),
                "statistics": {
                    "retrieved_count": len(retrieved_chunks),
                    "returned_count": len(reranked_chunks),
                    "knowledge_types": knowledge_types,
                    "file_types": file_types,
                    "extensions": extensions,
                    "repositories": repositories,
                    "image_results": image_files,
                    "document_results": document_files,
                    "drive_results": drive_files,
                    "elapsed_ms": (
                        time.perf_counter() - started
                    ) * 1000,
                },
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
            "statistics": {
                "retrieved_count": 0,
                "returned_count": 0,
                "knowledge_types": {},
                "file_types": {},
                "extensions": {},
                "repositories": {},
                "image_results": 0,
                "document_results": 0,
                "drive_results": 0,
            },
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
                chunk.get("knowledge_type"),
                chunk.get("repository_id"),
                chunk.get("document_id"),
                chunk.get("drive_file_id"),
                chunk.get("page_number"),
                chunk.get("chunk_id"),
            )

            if key in seen:
                continue

            seen.add(key)
            results.append(chunk)

        return results
    
    