"""
Enterprise Document Indexing Service

Responsibilities
----------------
- Generate embeddings
- Store document chunks
- Store vectors in Qdrant
"""

from __future__ import annotations

import logging
from typing import Any, Sequence

from sqlalchemy.orm import Session

from src.ai.embeddings.embedding_service import EmbeddingService
from src.ai.vectorstores.qdrant_service import QdrantService

from src.modules.documents.models.document_chunk_model import (
    DocumentChunk,
)
from src.modules.documents.models.document_model import (
    Document,
)
from src.modules.documents.repositories.document_chunk_repository import (
    DocumentChunkRepository,
)
from src.modules.documents.services.chunking_service import (
    TextChunk,
)
from src.core.config import settings


logger = logging.getLogger(__name__)


class IndexingService:
    """
    Converts document chunks into searchable vectors.
    """

    def __init__(
        self,
        db: Session,
        embedding_service: EmbeddingService | None = None,
        vector_store: QdrantService | None = None,
    ) -> None:

        self.embedding_service = (
            embedding_service or EmbeddingService()
        )

        self.vector_store = (
            vector_store or QdrantService()
        )

        self.chunk_repository = DocumentChunkRepository(db)

    # =====================================================
    # Public API
    # =====================================================

    async def index_document(
        self,
        *,
        document: Document,
        chunks: Sequence[TextChunk],
    ) -> None:
        """
        Index a document into the database and Qdrant.
        """

        logger.info(
            "Indexing document %s",
            document.id,
        )

        if not chunks:

            logger.warning(
                "Document %s contains no chunks.",
                document.id,
            )

            return

        try:

            # ==========================================
            # Generate Embeddings
            # ==========================================

            valid_chunks = [
                chunk
                for chunk in chunks
                if chunk.text.strip()
            ]

            if not valid_chunks:

                logger.warning(
                    "No valid chunks found for document %s",
                    document.id,
                )

                return

            texts = [
                chunk.text
                for chunk in valid_chunks
            ]

            logger.info(
                "Generating embeddings for %d chunks...",
                len(texts),
            )

            embeddings = (
                self.embedding_service.embed_documents(
                    texts
                )
            )

            if not embeddings:

                raise ValueError(
                    "Embedding service returned no embeddings."
                )

            logger.info(
                "Embeddings generated successfully."
            )

            if len(embeddings) != len(valid_chunks):

                raise ValueError(
                    "Embedding count does not match chunk count."
                )

            # ==========================================
            # Save Database Chunks
            # ==========================================

            database_chunks = [

                DocumentChunk(
                    document_id=document.id,
                    chunk_index=chunk.chunk_index,
                    page_number=chunk.page_number,
                    token_count=chunk.token_count,
                    text=chunk.text,
                )

                for chunk in valid_chunks

            ]

            logger.info(
                "Saving chunks to database..."
            )

            saved_chunks = (
                self.chunk_repository.bulk_create(
                    database_chunks
                )
            )

            logger.info(
                "Saved %d chunks.",
                len(saved_chunks),
            )

            if len(saved_chunks) != len(database_chunks):

                raise ValueError(
                    "Failed to save all document chunks."
                )

            # ==========================================
            # Build Qdrant Payload
            # ==========================================

            qdrant_chunks = []

            for saved_chunk, chunk, embedding in zip(
                saved_chunks,
                valid_chunks,
                embeddings,
            ):

                qdrant_chunks.append(
                    {
                        "chunk_id": saved_chunk.id,
                        "embedding": embedding,
                        "payload": self._build_payload(
                            document=document,
                            chunk=chunk,
                            chunk_id=saved_chunk.id,
                        ),
                    }
                )

            # ==========================================
            # Store Vectors
            # ==========================================

            logger.info(
                "Uploading vectors to Qdrant..."
            )

            inserted_count = (
                self.vector_store.upsert_chunks(
                    qdrant_chunks
                )
            )

            logger.info(
                "Qdrant indexing completed."
            )

            if inserted_count != len(qdrant_chunks):

                raise ValueError(
                    "Failed to index all document vectors."
                )

            logger.info("=" * 80)
            logger.info("DOCUMENT INDEXING COMPLETED")
            logger.info("Document ID : %s", document.id)
            logger.info("Chunks      : %d", inserted_count)
            logger.info("Provider    : Qdrant")
            logger.info("=" * 80)

        except Exception:

            logger.exception(
                "Failed to index document %s",
                document.id,
            )

            raise

    # =====================================================
    # Helpers
    # =====================================================

    @staticmethod
    def _build_payload(
        *,
        document: Document,
        chunk: TextChunk,
        chunk_id: int,
    ) -> dict[str, Any]:
        """
        Build the Qdrant payload.
        """

        return {
            "document_id": document.id,
            "chunk_id": chunk_id,
            "chunk_index": chunk.chunk_index,
            "page_number": chunk.page_number,
            "title": document.title,
            "filename": document.original_file_name,
            "uploaded_by": document.uploaded_by,
            "token_count": chunk.token_count,
            "character_count": len(chunk.text),
            "text": chunk.text,
            "file_type": getattr(document, "file_type", None),
            "processing_status": document.processing_status,
            "embedding_model": settings.qdrant.EMBEDDING_MODEL,
            "schema_version": 1,
        }