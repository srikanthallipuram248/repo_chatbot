"""
Generic document indexing pipeline.

Chunks
  ↓
Embeddings
  ↓
PostgreSQL
  ↓
Qdrant
"""

from __future__ import annotations

import logging
import uuid
from typing import Any, Sequence

from sqlalchemy.orm import Session

from src.ai.embeddings.embedding_service import EmbeddingService
from src.ai.vectorstores.qdrant_service import QdrantService
from src.core.config import settings
from src.modules.documents.models.document_chunk_model import DocumentChunk
from src.modules.documents.models.document_model import Document
from src.modules.documents.repositories.document_chunk_repository import (
    DocumentChunkRepository,
)
from src.modules.documents.services.chunking_service import TextChunk


logger = logging.getLogger(__name__)


class IndexingService:
    """Persist and index document chunks."""

    SCHEMA_VERSION = 4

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

    async def index_document(
        self,
        *,
        document: Document,
        chunks: Sequence[TextChunk],
        metadata: dict[str, Any] | None = None,
    ) -> int:

        valid_chunks = [
            chunk
            for chunk in chunks
            if chunk.text.strip()
        ]

        if not valid_chunks:
            raise ValueError(
                f"Document {document.id} contains no valid chunks."
            )

        embeddings = self.embedding_service.embed_documents(
            [chunk.text for chunk in valid_chunks]
        )

        self._validate_embeddings(
            embeddings,
            len(valid_chunks),
        )

        database_chunks = [
            DocumentChunk(
                document_id=document.id,
                chunk_index=chunk.chunk_index,
                token_count=chunk.token_count,
                text=chunk.text,
                chunk_metadata={
                    **(
                        chunk.metadata
                        if isinstance(
                            getattr(chunk, "metadata", None),
                            dict,
                        )
                        else {}
                    ),
                    "page_number": chunk.page_number,
                },
            )
            for chunk in valid_chunks
        ]

        saved_chunks = self.chunk_repository.bulk_create(
            database_chunks
        )

        points = [
            {
                "chunk_id": self._point_id(
                    document.id,
                    chunk.chunk_index,
                ),
                "embedding": embedding,
                "payload": self._build_payload(
                    document=document,
                    chunk=chunk,
                    database_chunk_id=saved.id,
                    metadata=metadata,
                ),
            }
            for saved, chunk, embedding in zip(
                saved_chunks,
                valid_chunks,
                embeddings,
            )
        ]

        self.vector_store.upsert_chunks(points)

        logger.info(
            "Document indexed: document=%s chunks=%d",
            document.id,
            len(points),
        )

        return len(points)

    @staticmethod
    def _chunk_metadata(
        chunk: TextChunk,
        metadata: dict[str, Any] | None,
    ) -> dict[str, Any]:

        result = dict(metadata or {})
        result.update(
            getattr(chunk, "metadata", {})
        )

        return result

    @staticmethod
    def _validate_embeddings(
        embeddings: Sequence[Sequence[float]],
        expected: int,
    ) -> None:

        if len(embeddings) != expected:
            raise ValueError(
                "Embedding count mismatch: "
                f"expected={expected} "
                f"actual={len(embeddings)}"
            )

        if not embeddings:
            raise ValueError(
                "No embeddings returned."
            )

        dimension = len(embeddings[0])

        if dimension == 0:
            raise ValueError(
                "Embedding vector has zero dimensions."
            )

        if any(
            len(vector) != dimension
            for vector in embeddings
        ):
            raise ValueError(
                "Embedding vectors have inconsistent dimensions."
            )

    @staticmethod
    def _point_id(
        document_id: int,
        chunk_index: int,
    ) -> str:

        return str(
            uuid.uuid5(
                uuid.NAMESPACE_URL,
                f"document:{document_id}:chunk:{chunk_index}",
            )
        )

    @staticmethod
    def _build_payload(
        *,
        document: Document,
        chunk: TextChunk,
        database_chunk_id: int,
        metadata: dict[str, Any] | None,
    ) -> dict[str, Any]:

        chunk_metadata = dict(
            metadata or {}
        )

        chunk_metadata.update(
            getattr(chunk, "metadata", {})
        )

        extension = (
            document.file_extension
            or ""
        ).lstrip(".").lower()

        payload = {
            "document_id": document.id,
            "chunk_id": database_chunk_id,
            "chunk_index": chunk.chunk_index,
            "title": document.title,
            "filename": document.original_file_name,
            "extension": extension,
            "mime_type": document.mime_type,
            "uploaded_by": document.uploaded_by,
            "knowledge_type": chunk_metadata.get(
                "knowledge_type",
                "document",
            ),
            "token_count": chunk.token_count,
            "character_count": len(chunk.text),
            "text": chunk.text,
            "processing_status": document.processing_status,
            "embedding_model": settings.qdrant.EMBEDDING_MODEL,
            "schema_version": IndexingService.SCHEMA_VERSION,
            "metadata": chunk_metadata,
        }

        return payload