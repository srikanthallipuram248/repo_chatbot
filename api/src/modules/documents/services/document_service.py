from __future__ import annotations

from fastapi import (
    BackgroundTasks,
    HTTPException,
    UploadFile,
    status,
)
from sqlalchemy.orm import Session
from pathlib import Path
from fastapi.responses import FileResponse

from src.modules.documents.enums.document_status import (
    DocumentStatus,
)
from src.modules.documents.models.document_model import (
    Document,
)
from src.modules.documents.repositories.document_repository import (
    DocumentRepository,
)
from src.modules.documents.schemas.stored_file_info import (
    StoredFileInfo,
)
from src.modules.documents.schemas.upload_response import (
    UploadResponse,
)
from src.modules.documents.services.document_processor import (
    DocumentProcessor,
)
from src.modules.documents.services.storage_service import (
    StorageService,
)

from src.core.logging import get_logger

logger = get_logger(__name__)


class DocumentService:
    """
    Enterprise Document Service

    Responsibilities
    ----------------
    • Store uploaded documents
    • Detect duplicate files
    • Create document records
    • Trigger document processing
    """

    def __init__(
        self,
        db: Session,
    ) -> None:

        self.db = db

        self.repository = DocumentRepository(db)

        self.storage_service = StorageService()

    # ==========================================================
    # Upload Local File
    # ==========================================================

    async def upload_document(
        self,
        *,
        title: str,
        file: UploadFile,
        uploaded_by: int,
        background_tasks: BackgroundTasks,
    ) -> UploadResponse:

        logger.info(
            "Uploading document: %s",
            file.filename,
        )

        file_info: StoredFileInfo | None = None

        try:

            file_info = await self.storage_service.save_upload_file(file)

            logger.info(
                "File stored successfully: %s",
                file_info.stored_file_name,
            )

            document = await self.create_document_from_file(
                title=title,
                file_info=file_info,
                uploaded_by=uploaded_by,
            )

            logger.info(
                "Document %d created. Scheduling background processing.",
                document.id,
            )

            processor = DocumentProcessor(self.db)

            logger.debug(
                "Adding document %d to background processing queue.",
                document.id,
            )

            background_tasks.add_task(
                processor.process_document,
                document.id,
            )

            logger.info(
                "Document %s uploaded successfully.",
                document.id,
            )

            return UploadResponse(
                id=document.id,
                message="Document uploaded successfully.",
                processing_status=document.processing_status,
            )

        except HTTPException:
            # Duplicate document or other HTTP errors.
            # The file has already been handled.
            raise

        except Exception:

            if file_info is not None:

                self.storage_service.delete_file(file_info.file_path)

            logger.exception("Failed to upload document.")

            raise

    # ==========================================================
    # Shared Document Creation
    # ==========================================================

    async def create_document_from_file(
        self,
        *,
        title: str,
        file_info: StoredFileInfo,
        uploaded_by: int,
        force_upload: bool = False,
    ) -> Document:
        """
        Shared document creation pipeline.

        Used by:
            • Local Upload
            • Google Drive
            • OneDrive
            • Dropbox
            • SharePoint
            • Amazon S3
        """

        existing = None

        if not force_upload:

            existing = self.repository.get_by_hash(
                file_info.file_hash,
            )

            if existing:

                if not self.storage_service.file_exists(
                    existing.file_path,
                ):

                    logger.warning(
                        "Removing stale document record %s because the file is missing.",
                        existing.id,
                    )

                    self.repository.delete(existing)

                    existing = None

            if existing:

                self.storage_service.delete_file(
                    file_info.file_path,
                )

                logger.warning(
                    "Duplicate document upload detected: %s",
                    existing.id,
                )

                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail={
                        "code": "DUPLICATE_DOCUMENT",
                        "message": "This document has already been uploaded.",
                        "document_id": existing.id,
                        "document_title": existing.title,
                        "uploaded_at": (
                            existing.created_at.isoformat()
                            if getattr(existing, "created_at", None)
                            else None
                        ),
                    },
                )

        document = Document(
            title=title,
            original_file_name=file_info.original_file_name,
            stored_file_name=file_info.stored_file_name,
            file_path=file_info.file_path,
            file_extension=file_info.file_extension,
            mime_type=file_info.mime_type,
            file_size=file_info.file_size,
            file_hash=file_info.file_hash,
            uploaded_by=uploaded_by,
            processing_status=DocumentStatus.UPLOADED.value,
        )

        document = self.repository.create(document)

        logger.info(
            "Created document record %s",
            document.id,
        )

        return document

    # ==========================================================
    # Get Document
    # ==========================================================

    async def get_document(
        self,
        *,
        document_id: int,
    ) -> Document:

        document = self.repository.get_by_id(document_id)

        if document is None:

            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found.",
            )

        return document

    # ==========================================================
    # List Documents
    # ==========================================================

    async def list_documents(
        self,
    ) -> list[Document]:

        return self.repository.get_all()



    # ==========================================================
    # Preview Document
    # ==========================================================

    async def preview_document(
        self,
        *,
        document_id: int,
    ) -> FileResponse:

        document = self.repository.get_by_id(
            document_id,
        )

        if document is None:

            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found.",
            )

        path = Path(document.file_path)

        if not path.exists():

            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document file not found.",
            )

        return FileResponse(
            path=path,
            media_type=document.mime_type,
            filename=document.original_file_name,
        )

    # ==========================================================
    # Delete Document
    # ==========================================================

    async def delete_document(
        self,
        *,
        document_id: int,
    ) -> None:

        document = self.repository.get_by_id(document_id)

        if document is None:

            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found.",
            )

        logger.info(
            "Deleting document %s",
            document.id,
        )

        self.storage_service.delete_file(document.file_path)

        self.repository.delete(document)

        logger.info(
            "Document %s deleted successfully.",
            document.id,
        )
