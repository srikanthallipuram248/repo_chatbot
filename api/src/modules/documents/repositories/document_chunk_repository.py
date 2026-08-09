"""
Document Chunk Repository

Handles persistence and lexical retrieval of document chunks.
"""

from __future__ import annotations

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from src.modules.documents.models.document_chunk_model import DocumentChunk


class DocumentChunkRepository:
    """Persistence and retrieval layer for document chunks."""

    def __init__(self, db: Session) -> None:
        self.db = db

    # =========================================================
    # CREATE
    # =========================================================

    def create(self, chunk: DocumentChunk) -> DocumentChunk:
        self.db.add(chunk)
        self.db.commit()
        self.db.refresh(chunk)
        return chunk

    def bulk_create(
        self,
        chunks: list[DocumentChunk],
    ) -> list[DocumentChunk]:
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
        stmt = (
            select(DocumentChunk)
            .where(DocumentChunk.document_id == document_id)
            .order_by(DocumentChunk.chunk_index)
        )

        return list(self.db.scalars(stmt).all())

    def get_by_id(
        self,
        chunk_id: int,
    ) -> DocumentChunk | None:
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

        This search intentionally does not depend on Qdrant.
        That allows exact terms such as product names,
        identifiers, acronyms and technical keywords to be
        found even when semantic vector similarity is weak.
        """

        if limit <= 0:
            return []

        stmt = select(DocumentChunk)

        if document_ids:
            stmt = stmt.where(
                DocumentChunk.document_id.in_(
                    [int(document_id) for document_id in document_ids]
                )
            )

        stmt = (
            stmt
            .order_by(
                DocumentChunk.document_id,
                DocumentChunk.chunk_index,
            )
            .limit(limit)
        )

        return list(
            self.db.scalars(stmt).all()
        )

    # =========================================================
    # COUNT
    # =========================================================

    def count_by_document(
        self,
        document_id: int,
    ) -> int:
        stmt = (
            select(func.count())
            .select_from(DocumentChunk)
            .where(
                DocumentChunk.document_id == document_id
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
        self.db.execute(
            delete(DocumentChunk).where(
                DocumentChunk.document_id == document_id
            )
        )

        self.db.commit()