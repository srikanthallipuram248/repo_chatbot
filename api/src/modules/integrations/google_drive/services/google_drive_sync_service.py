from __future__ import annotations

from typing import Any

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from src.core.logging import get_logger

from src.modules.documents.services.document_service import (
    DocumentService,
)
from src.modules.documents.services.storage_service import (
    StorageService,
)

from src.modules.integrations.google_drive.models.google_drive_account_model import (
    GoogleDriveAccount,
)

from src.modules.integrations.google_drive.repositories.google_drive_account_repository import (
    GoogleDriveAccountRepository,
)

from src.modules.integrations.google_drive.services.google_drive_auth_service import (
    GoogleDriveAuthService,
)

from src.modules.integrations.google_drive.services.google_drive_service import (
    GoogleDriveService,
)


logger = get_logger(__name__)


class GoogleDriveSyncService:
    """
    Generic Google Drive → Document synchronization service.

    Responsibilities
    ----------------
    Google Drive
        ↓
    Validate account ownership
        ↓
    Download / export file
        ↓
    Store file locally
        ↓
    Create Document record
        ↓
    Return document

    Does NOT:
    - parse document content
    - chunk text
    - generate embeddings
    - write vectors to Qdrant
    - perform chat retrieval
    - generate AI answers

    DocumentProcessor owns the processing/indexing pipeline.
    """

    # ==========================================================
    # Initialization
    # ==========================================================

    def __init__(
        self,
        db: Session,
    ) -> None:

        self.db = db

        self.account_repository = (
            GoogleDriveAccountRepository(db)
        )

        self.document_service = (
            DocumentService(db)
        )

        self.storage_service = (
            StorageService()
        )

    # ==========================================================
    # Account Validation
    # ==========================================================

    def _get_account(
        self,
        *,
        user_id: int,
        account_id: int,
    ) -> GoogleDriveAccount:
        """
        Validate that the requested Google Drive account
        belongs to the current user and is active.
        """

        account = (
            self.account_repository.get_user_account(
                user_id=user_id,
                account_id=account_id,
            )
        )

        if account is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=(
                    "Google Drive account not found."
                ),
            )

        if not account.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=(
                    "Google Drive account is inactive."
                ),
            )

        return account

    # ==========================================================
    # Drive Service
    # ==========================================================

    def _create_drive_service(
        self,
    ) -> GoogleDriveService:
        """
        Create a Google Drive API client using the
        application's OAuth token service.
        """

        auth_service = (
            GoogleDriveAuthService(
                self.db
            )
        )

        return GoogleDriveService(
            auth_service=auth_service,
        )

    # ==========================================================
    # Import Single File
    # ==========================================================

    async def import_file(
        self,
        *,
        user_id: int,
        account_id: int,
        file_id: str,
        force_upload: bool = False,
    ) -> Any | None:
        """
        Import one Google Drive file.

        Flow
        ----
        1. Validate account
        2. Download/export Drive file
        3. Save bytes locally
        4. Create Document record

        Returns
        -------
        Document
            Successfully imported document.

        None
            Drive item was a folder.

        Raises
        ------
        ValueError
            Invalid/unsupported Drive file.

        HTTPException
            Account validation failure.
        """

        file_id = (
            str(file_id)
            .strip()
        )

        if not file_id:
            raise ValueError(
                "Google Drive file ID cannot be empty."
            )

        # ------------------------------------------------------
        # Validate Account
        # ------------------------------------------------------

        account = self._get_account(
            user_id=user_id,
            account_id=account_id,
        )

        logger.info(
            "Google Drive import started | "
            "user=%s account=%s file=%s",
            user_id,
            account.id,
            file_id,
        )

        # ------------------------------------------------------
        # Create Drive Service
        # ------------------------------------------------------

        drive_service = (
            self._create_drive_service()
        )

        try:

            file_bytes, metadata = (
                drive_service.get_file_bytes(
                    account_id=account.id,
                    file_id=file_id,
                )
            )

        finally:

            drive_service.close()

        # ------------------------------------------------------
        # Folder
        # ------------------------------------------------------

        if file_bytes is None:

            logger.info(
                "Google Drive item is a folder; "
                "skipping import | file=%s",
                file_id,
            )

            return None

        # ------------------------------------------------------
        # Validate Metadata
        # ------------------------------------------------------

        file_name = (
            str(
                metadata.get(
                    "name",
                    "",
                )
            )
            .strip()
        )

        if not file_name:
            raise ValueError(
                "Google Drive file has no valid file name."
            )

        mime_type = (
            metadata.get(
                "mimeType"
            )
        )

        # ------------------------------------------------------
        # Store File
        # ------------------------------------------------------

        file_info = (
            self.storage_service.save_bytes(
                data=file_bytes,
                original_file_name=file_name,
                mime_type=mime_type,
            )
        )

        logger.info(
            "Google Drive file stored | "
            "file=%s name=%s size=%d",
            file_id,
            file_name,
            len(file_bytes),
        )

        # ------------------------------------------------------
        # Create Document
        # ------------------------------------------------------

        document = (
            await self.document_service
            .create_document_from_file(
                title=file_name,
                file_info=file_info,
                uploaded_by=user_id,
                force_upload=force_upload,
            )
        )

        logger.info(
            "Google Drive document created | "
            "file=%s document=%s",
            file_id,
            getattr(
                document,
                "id",
                None,
            ),
        )

        return document

    # ==========================================================
    # Import Multiple Files
    # ==========================================================

    async def import_files(
        self,
        *,
        user_id: int,
        account_id: int,
        file_ids: list[str],
        force_upload: bool = False,
    ) -> dict[str, Any]:
        """
        Import multiple Google Drive files independently.

        Each file is processed independently so that one
        invalid/unsupported file does not prevent other
        selected files from importing.

        Returns
        -------
        {
            "documents": [...],
            "imported": [...],
            "skipped": [...],
            "failed": [...]
        }
        """

        # ------------------------------------------------------
        # Validate Account Once
        # ------------------------------------------------------

        self._get_account(
            user_id=user_id,
            account_id=account_id,
        )

        # ------------------------------------------------------
        # Normalize IDs
        # ------------------------------------------------------

        normalized_ids = list(
            dict.fromkeys(
                str(file_id).strip()
                for file_id in file_ids
                if str(file_id).strip()
            )
        )

        if not normalized_ids:
            return {
                "documents": [],
                "imported": [],
                "skipped": [],
                "failed": [],
            }

        documents: list[Any] = []

        imported: list[dict[str, Any]] = []

        skipped: list[dict[str, Any]] = []

        failed: list[dict[str, Any]] = []

        # ------------------------------------------------------
        # Import Each File Independently
        # ------------------------------------------------------

        for file_id in normalized_ids:

            try:

                document = (
                    await self.import_file(
                        user_id=user_id,
                        account_id=account_id,
                        file_id=file_id,
                        force_upload=force_upload,
                    )
                )

                # ------------------------------------------------
                # Folder / skipped item
                # ------------------------------------------------

                if document is None:

                    skipped.append(
                        {
                            "file_id": file_id,
                            "reason": "folder",
                        }
                    )

                    continue

                # ------------------------------------------------
                # Successfully imported
                # ------------------------------------------------

                documents.append(
                    document
                )

                imported.append(
                    {
                        "file_id": file_id,
                        "document_id": getattr(
                            document,
                            "id",
                            None,
                        ),
                        "status": "imported",
                    }
                )

                logger.info(
                    "Google Drive file imported successfully | "
                    "file=%s document=%s",
                    file_id,
                    getattr(
                        document,
                        "id",
                        None,
                    ),
                )

            except HTTPException:
                # Account/authentication/authorization failures
                # should not be silently converted into a file error.
                raise

            except Exception as exc:

                logger.exception(
                    "Google Drive file import failed | "
                    "file=%s",
                    file_id,
                )

                failed.append(
                    {
                        "file_id": file_id,
                        "status": "failed",
                        "error": str(exc),
                    }
                )

                # Continue importing other selected files.
                continue

        # ------------------------------------------------------
        # Summary
        # ------------------------------------------------------

        result = {
            "documents": documents,
            "imported": imported,
            "skipped": skipped,
            "failed": failed,
        }

        logger.info(
            "Google Drive import completed | "
            "requested=%d imported=%d skipped=%d failed=%d",
            len(normalized_ids),
            len(imported),
            len(skipped),
            len(failed),
        )

        return result