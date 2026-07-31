from __future__ import annotations

from typing import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.modules.documents.models.document_model import Document


class DocumentRepository:
    """
    Repository for Document database operations.
    """

    def __init__(self, db: Session):

        self.db = db

    # ==========================================================
    # Create
    # ==========================================================

    def create(
        self,
        document: Document,
    ) -> Document:

        self.db.add(document)
        self.db.commit()
        self.db.refresh(document)

        return document

    # ==========================================================
    # Get By ID
    # ==========================================================

    def get_by_id(
        self,
        document_id: int,
    ) -> Document | None:

        stmt = (
            select(Document)
            .where(Document.id == document_id)
        )

        return self.db.scalar(stmt)

    # ==========================================================
    # Get By File Hash
    # ==========================================================

    def get_by_hash(
        self,
        file_hash: str,
    ) -> Document | None:

        stmt = (
            select(Document)
            .where(Document.file_hash == file_hash)
        )

        return self.db.scalar(stmt)

    # ==========================================================
    # List Documents
    # ==========================================================

    def get_all(
        self,
    ) -> Sequence[Document]:

        stmt = (
            select(Document)
            .order_by(Document.created_at.desc())
        )

        return self.db.scalars(stmt).all()

    # ==========================================================
    # Update
    # ==========================================================

    def update(
        self,
        document: Document,
    ) -> Document:

        self.db.commit()
        self.db.refresh(document)

        return document

    # ==========================================================
    # Delete
    # ==========================================================

    def delete(
        self,
        document: Document,
    ) -> None:

        self.db.delete(document)
        self.db.commit()