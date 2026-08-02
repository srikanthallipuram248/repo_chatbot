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
import uuid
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
        metadata: dict[str, Any] | None = None,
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

                # Generate UUID for Qdrant Point ID
                point_id = str(uuid.uuid4())

                print("\n========== CHUNK ==========")
                print("Database Chunk ID :", saved_chunk.id)
                print("Qdrant Point ID   :", point_id)
                print("Embedding Size    :", len(embedding))
                print("===========================\n")

                qdrant_chunks.append(
                    {
                        # Qdrant Point ID (UUID)
                        "chunk_id": point_id,

                        "embedding": embedding,

                        "payload": self._build_payload(
                            document=document,
                            chunk=chunk,

                            # Keep original DB chunk ID in payload
                            chunk_id=saved_chunk.id,

                            metadata=metadata,
                        ),
                    }
                )

            # ==========================================
            # Store Vectors
            # ==========================================

            logger.info(
                "Uploading vectors to Qdrant..."
            )

            print("\n========== QDRANT UPSERT ==========")

            for point in qdrant_chunks[:5]:
                print("Point ID :", point["chunk_id"])
                print("Type     :", type(point["chunk_id"]))

            print("===================================\n")
            
            print("\n========== INDEXING ==========")

            for chunk in qdrant_chunks[:5]:
                print("Chunk ID :", chunk["chunk_id"])
                print("Type     :", type(chunk["chunk_id"]))

            print("==============================\n")
            
            print("\n============================")
            print("READY TO UPSERT")
            print("Chunks:", len(qdrant_chunks))
            print("============================")

            for chunk in qdrant_chunks[:3]:
                print(chunk["chunk_id"])

            inserted_count_indexing_service = (
                self.vector_store.upsert_chunks(
                    qdrant_chunks
                )
            )
            
            print("\n============================")
            print("INSERTED:", inserted_count_indexing_service)
            print("============================")

            logger.info(
                "Qdrant indexing completed."
            )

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
        metadata: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Build rich metadata payload for Qdrant.
        """

        metadata = metadata or {}

        file_name = document.original_file_name or ""

        extension = (
            file_name.split(".")[-1].lower()
            if "." in file_name
            else ""
        )

        knowledge_type = metadata.get(
            "knowledge_type",
            "document",
        )

        return {
            # -------------------------------------------------
            # Core IDs
            # -------------------------------------------------
            "document_id": document.id,
            "chunk_id": chunk_id,
            "chunk_index": chunk.chunk_index,

            # -------------------------------------------------
            # Knowledge Type
            # -------------------------------------------------
            "knowledge_type": knowledge_type,

            # -------------------------------------------------
            # File Information
            # -------------------------------------------------
            "title": document.title,
            "filename": file_name,
            "file_type": getattr(document, "file_type", None),
            "extension": extension,
            "mime_type": getattr(
                document,
                "mime_type",
                None,
            ),

            # -------------------------------------------------
            # Owner
            # -------------------------------------------------
            "uploaded_by": document.uploaded_by,

            # -------------------------------------------------
            # Chunk Information
            # -------------------------------------------------
            "page_number": chunk.page_number,
            "token_count": chunk.token_count,
            "character_count": len(chunk.text),
            "text": chunk.text,

            # -------------------------------------------------
            # Processing
            # -------------------------------------------------
            "processing_status": document.processing_status,

            # -------------------------------------------------
            # AI Knowledge Metadata
            # -------------------------------------------------
            "ocr_text": metadata.get(
                "ocr_text",
            ),

            "image_summary": metadata.get(
                "image_summary",
            ),

            "caption": metadata.get(
                "caption",
            ),

            "objects": metadata.get(
                "objects",
                [],
            ),

            # -------------------------------------------------
            # Future Connectors
            # -------------------------------------------------
            "repository_id": metadata.get(
                "repository_id",
            ),

            "drive_file_id": metadata.get(
                "drive_file_id",
            ),

            "database_table": metadata.get(
                "database_table",
            ),

            "sheet_name": metadata.get(
                "sheet_name",
            ),

            "worksheet": metadata.get(
                "worksheet",
            ),

            # -------------------------------------------------
            # Embedding Metadata
            # -------------------------------------------------
            "embedding_model": settings.qdrant.EMBEDDING_MODEL,
            "schema_version": 2,
        }