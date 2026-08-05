"""
Document Chunk Repository

Responsibilities
----------------
- Save chunks
- Bulk save chunks
- Retrieve document chunks
- Delete document chunks
"""

from __future__ import annotations

from sqlalchemy import (
    func,
    select,
)
from sqlalchemy.orm import Session

from src.modules.documents.models.document_chunk_model import (
    DocumentChunk,
)


class DocumentChunkRepository:

    def __init__(self, db: Session):

        self.db = db

    # ======================================================
    # Create
    # ======================================================

    def create(
        self,
        chunk: DocumentChunk,
    ) -> DocumentChunk:

        self.db.add(chunk)
        self.db.commit()
        self.db.refresh(chunk)

        return chunk

    # ======================================================
    # Bulk Create
    # ======================================================

    def bulk_create(
        self,
        chunks: list[DocumentChunk],
    ) -> list[DocumentChunk]:

        if not chunks:
            return []

        self.db.add_all(chunks)
        self.db.commit()

        for chunk in chunks:
            self.db.refresh(chunk)

        return chunks

    # ======================================================
    # Get By Document
    # ======================================================

    def get_by_document_id(
        self,
        document_id: int,
    ) -> list[DocumentChunk]:

        stmt = (
            select(DocumentChunk)
            .where(
                DocumentChunk.document_id == document_id
            )
            .order_by(DocumentChunk.chunk_index)
        )

        return list(
            self.db.scalars(stmt).all()
        )

    # ======================================================
    # Get By Chunk Id
    # ======================================================

    def get_by_id(
        self,
        chunk_id: int,
    ) -> DocumentChunk | None:

        stmt = (
            select(DocumentChunk)
            .where(DocumentChunk.id == chunk_id)
        )

        return self.db.scalar(stmt)

    # ======================================================
    # Count
    # ======================================================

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

    # ======================================================
    # Delete
    # ======================================================

    def delete_by_document(
        self,
        document_id: int,
    ) -> None:

        stmt = (
            select(DocumentChunk)
            .where(
                DocumentChunk.document_id == document_id
            )
        )

        chunks = self.db.scalars(stmt).all()

        for chunk in chunks:
            self.db.delete(chunk)

        self.db.commit()