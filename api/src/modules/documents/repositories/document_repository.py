from __future__ import annotations

from typing import Sequence

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from src.modules.documents.models.document_model import Document


class DocumentRepository:
    """
    Repository for Document database operations.

    Responsible only for database access.

    Supports:
    - Create
    - Read
    - List
    - Count
    - Recent documents
    - Search by filename
    - Search by MIME type
    - Image documents
    - Update
    - Delete
    """

    def __init__(self, db: Session) -> None:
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
            .where(
                Document.id == document_id
            )
        )

        return self.db.scalar(stmt)

    
    
    # ==========================================================
    # Get Multiple Documents By IDs
    # ==========================================================

    def get_by_ids(
        self,
        document_ids: Sequence[int],
    ) -> list[Document]:

        if not document_ids:
            return []

        ids = list(
            dict.fromkeys(
                int(document_id)
                for document_id in document_ids
            )
        )

        stmt = (
            select(Document)
            .where(
                Document.id.in_(ids)
            )
        )

        documents = list(
            self.db.scalars(stmt).all()
        )

        # Preserve the order supplied by the caller.
        documents_by_id = {
            document.id: document
            for document in documents
        }

        return [
            documents_by_id[document_id]
            for document_id in ids
            if document_id in documents_by_id
        ]

    # ==========================================================
    # Get By File Hash
    # ==========================================================

    def get_by_hash(
        self,
        file_hash: str,
    ) -> Document | None:

        stmt = (
            select(Document)
            .where(
                Document.file_hash == file_hash
            )
        )

        return self.db.scalar(stmt)

    # ==========================================================
    # List Documents
    # ==========================================================

    def get_all(
        self,
        user_id: int | None = None,
    ) -> Sequence[Document]:

        stmt = select(Document)

        if user_id is not None:
            stmt = stmt.where(
                Document.uploaded_by == user_id
            )

        stmt = stmt.order_by(
            Document.created_at.desc()
        )

        return self.db.scalars(stmt).all()

    # ==========================================================
    # Count Documents
    # ==========================================================

    def count(
        self,
        user_id: int | None = None,
    ) -> int:

        stmt = select(
            func.count(Document.id)
        )

        if user_id is not None:
            stmt = stmt.where(
                Document.uploaded_by == user_id
            )

        return self.db.scalar(stmt) or 0

    # ==========================================================
    # Recent Documents
    # ==========================================================

    def get_recent(
        self,
        *,
        user_id: int | None = None,
        limit: int = 10,
    ) -> list[Document]:

        limit = max(1, min(limit, 100))

        stmt = select(Document)

        if user_id is not None:
            stmt = stmt.where(
                Document.uploaded_by == user_id
            )

        stmt = (
            stmt
            .order_by(
                Document.created_at.desc()
            )
            .limit(limit)
        )

        return list(
            self.db.scalars(stmt).all()
        )

    # ==========================================================
    # Search Documents By Name
    # ==========================================================

    def search_by_name(
        self,
        *,
        user_id: int | None = None,
        name: str,
        limit: int = 20,
    ) -> list[Document]:

        name = name.strip()

        if not name:
            return []

        limit = max(1, min(limit, 100))

        stmt = select(Document).where(
            Document.original_file_name.ilike(
                f"%{name}%"
            )
        )

        if user_id is not None:
            stmt = stmt.where(
                Document.uploaded_by == user_id
            )

        stmt = (
            stmt
            .order_by(
                Document.created_at.desc()
            )
            .limit(limit)
        )

        return list(
            self.db.scalars(stmt).all()
        )

    # ==========================================================
    # Get By MIME Type
    # ==========================================================

    def get_by_mime_type(
        self,
        *,
        user_id: int | None = None,
        mime_type: str,
        limit: int = 20,
    ) -> list[Document]:

        mime_type = mime_type.strip()

        if not mime_type:
            return []

        limit = max(1, min(limit, 100))

        stmt = select(Document).where(
            Document.mime_type == mime_type
        )

        if user_id is not None:
            stmt = stmt.where(
                Document.uploaded_by == user_id
            )

        stmt = (
            stmt
            .order_by(
                Document.created_at.desc()
            )
            .limit(limit)
        )

        return list(
            self.db.scalars(stmt).all()
        )

    # ==========================================================
    # Get By MIME Prefix
    # ==========================================================

    def get_by_mime_prefix(
        self,
        *,
        user_id: int | None = None,
        mime_prefix: str,
        limit: int = 50,
    ) -> list[Document]:

        mime_prefix = mime_prefix.strip()

        if not mime_prefix:
            return []

        limit = max(1, min(limit, 100))

        stmt = select(Document).where(
            Document.mime_type.ilike(
                f"{mime_prefix}%"
            )
        )

        if user_id is not None:
            stmt = stmt.where(
                Document.uploaded_by == user_id
            )

        stmt = (
            stmt
            .order_by(
                Document.created_at.desc()
            )
            .limit(limit)
        )

        return list(
            self.db.scalars(stmt).all()
        )

    # ==========================================================
    # Get Images
    # ==========================================================

    def get_images(
        self,
        *,
        user_id: int | None = None,
        limit: int = 50,
    ) -> list[Document]:

        return self.get_by_mime_prefix(
            user_id=user_id,
            mime_prefix="image/",
            limit=limit,
        )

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