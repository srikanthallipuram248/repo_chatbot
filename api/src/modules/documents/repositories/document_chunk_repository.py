"""
Document Chunk Repository

Handles persistence and lexical retrieval of document chunks.
"""

from __future__ import annotations

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from src.modules.documents.models.document_chunk_model import (
    DocumentChunk,
)


class DocumentChunkRepository:
    """
    Persistence and retrieval layer for document chunks.
    """

    def __init__(
        self,
        db: Session,
    ) -> None:
        self.db = db

    # =========================================================
    # CREATE
    # =========================================================

    def create(
        self,
        chunk: DocumentChunk,
    ) -> DocumentChunk:
        """
        Create a single document chunk.
        """

        self.db.add(chunk)
        self.db.commit()
        self.db.refresh(chunk)

        return chunk

    def bulk_create(
        self,
        chunks: list[DocumentChunk],
    ) -> list[DocumentChunk]:
        """
        Create multiple document chunks.
        """

        if not chunks:
            return []

        self.db.add_all(chunks)
        self.db.commit()

        return chunks

    # =========================================================
    # READ
    # =========================================================

    def get_by_document_id(
        self,
        document_id: int,
    ) -> list[DocumentChunk]:
        """
        Return all chunks belonging to a document.
        """

        stmt = (
            select(DocumentChunk)
            .where(
                DocumentChunk.document_id == document_id,
            )
            .order_by(
                DocumentChunk.chunk_index,
            )
        )

        return list(
            self.db.scalars(
                stmt
            ).all()
        )

    def get_by_id(
        self,
        chunk_id: int,
    ) -> DocumentChunk | None:
        """
        Return a chunk by ID.
        """

        return self.db.get(
            DocumentChunk,
            chunk_id,
        )

    # =========================================================
    # SEARCH
    # =========================================================

    def get_searchable_chunks(
        self,
        *,
        document_ids: list[int] | None = None,
        limit: int = 5000,
    ) -> list[DocumentChunk]:
        """
        Return document chunks for lexical/BM25 retrieval.

        This repository is responsible only for generic
        document-chunk retrieval.

        Repository-specific retrieval must be handled by
        the repository/code search pipeline using CodeChunk,
        because DocumentChunk has no repository_id.
        """

        if limit <= 0:
            return []

        stmt = select(
            DocumentChunk,
        )

        # -----------------------------------------------------
        # Document scope
        # -----------------------------------------------------

        if document_ids:
            normalized_document_ids: list[int] = []

            for document_id in document_ids:
                try:
                    normalized_document_ids.append(
                        int(document_id)
                    )
                except (
                    TypeError,
                    ValueError,
                ):
                    continue

            if normalized_document_ids:
                stmt = stmt.where(
                    DocumentChunk.document_id.in_(
                        normalized_document_ids
                    )
                )

        # -----------------------------------------------------
        # Ordering / limit
        # -----------------------------------------------------

        stmt = (
            stmt
            .order_by(
                DocumentChunk.document_id,
                DocumentChunk.chunk_index,
            )
            .limit(limit)
        )

        return list(
            self.db.scalars(
                stmt
            ).all()
        )

    # =========================================================
    # COUNT
    # =========================================================

    def count_by_document(
        self,
        document_id: int,
    ) -> int:
        """
        Count chunks belonging to a document.
        """

        stmt = (
            select(
                func.count()
            )
            .select_from(
                DocumentChunk,
            )
            .where(
                DocumentChunk.document_id
                == document_id,
            )
        )

        return self.db.scalar(stmt) or 0

    # =========================================================
    # DELETE
    # =========================================================

    def delete_by_document(
        self,
        document_id: int,
    ) -> None:
        """
        Delete all chunks belonging to a document.
        """

        self.db.execute(
            delete(
                DocumentChunk,
            ).where(
                DocumentChunk.document_id
                == document_id,
            )
        )

        self.db.commit()