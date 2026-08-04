from __future__ import annotations
from fastapi import (
    HTTPException,
    status,
)

from sqlalchemy.orm import Session

from src.modules.integrations.google_drive.models.google_drive_account_model import (
    GoogleDriveAccount,
)

from src.modules.documents.services.document_service import (
    DocumentService,
)
from src.modules.documents.services.storage_service import (
    StorageService,
)
from src.modules.integrations.google_drive.repositories.google_drive_account_repository import (
    GoogleDriveAccountRepository,
)
from src.modules.integrations.google_drive.services.google_drive_service import (
    GoogleDriveService,
)
from src.modules.integrations.google_drive.services.google_drive_auth_service import (
    GoogleDriveAuthService,
)

class GoogleDriveSyncService:
    """
    Handles importing Google Drive files into the document system.

    Responsibilities
    ----------------
    • Validate Google account ownership
    • Download Google Drive files
    • Store files locally
    • Create Document records

    Does NOT:
    • Parse documents
    • Chunk documents
    • Generate embeddings
    • Index Qdrant

    Those responsibilities belong to DocumentProcessor.
    """

    def __init__(
        self,
        db: Session,
    ):
        self.db = db

        self.account_repository = GoogleDriveAccountRepository(db)

        self.document_service = DocumentService(db)

        self.storage_service = StorageService()
    

    # ==========================================================
    # Get Google Account
    # ==========================================================

    def _get_account(
        self,
        *,
        user_id: int,
        account_id: int,
    ) -> GoogleDriveAccount:
        """
        Returns the user's Google Drive account.

        Raises:
            404 -> Account not found
            403 -> Account inactive
        """

        account = self.account_repository.get_user_account(
            user_id=user_id,
            account_id=account_id,
        )

        if account is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Google Drive account not found.",
            )

        if not account.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Google Drive account is inactive.",
            )

        return account

    # ==========================================================
    # Create Google Drive Service
    # ==========================================================

    def _create_drive_service(
        self,
    ) -> GoogleDriveService:

        auth_service = GoogleDriveAuthService(self.db)

        return GoogleDriveService(
            auth_service=auth_service,
        )
    

    # ==========================================================
    # Import Single Google Drive File
    # ==========================================================

    async def import_file(
        self,
        *,
        user_id: int,
        account_id: int,
        file_id: str,
        force_upload: bool = False,
    ):
        """
        Import a single Google Drive file.

        Flow
        ----
        1. Validate Google account
        2. Create Google Drive service
        3. Download file
        4. Store locally
        5. Create Document record
        """

        # ------------------------------------------------------
        # Validate Account
        # ------------------------------------------------------

        account = self._get_account(
            user_id=user_id,
            account_id=account_id,
        )

        # ------------------------------------------------------
        # Google Drive Client
        # ------------------------------------------------------

        drive_service = self._create_drive_service()

        try:
            result = drive_service.get_file_bytes(
                account_id=account.id,
                file_id=file_id,
            )

            if result[0] is None:
                return None

            file_bytes, metadata = result
        finally:
            drive_service.close()

        file_info = self.storage_service.save_bytes(
            data=file_bytes,
            original_file_name=metadata["name"],
            mime_type=metadata.get("mimeType"),
        )

        document = await self.document_service.create_document_from_file(
            title=metadata["name"],
            file_info=file_info,
            uploaded_by=user_id,
            force_upload=force_upload,
        )

        return document


    # ==========================================================
    # Import Multiple Google Drive Files
    # ==========================================================

    async def import_files(
        self,
        *,
        user_id: int,
        account_id: int,
        file_ids: list[str],
        force_upload: bool = False,
    ):
        """
        Import multiple Google Drive files.

        Folders are skipped automatically.
        """

        documents = []

        for file_id in file_ids:

            try:
                document = await self.import_file(
                    user_id=user_id,
                    account_id=account_id,
                    file_id=file_id,
                    force_upload=force_upload,
                )

                if document is not None:
                    documents.append(document)

            except ValueError as e:

                # Skip Google Drive folders
                if "Folders cannot be downloaded" in str(e):
                    print(f"Skipping folder: {file_id}")
                    continue

                raise

        return documents