from __future__ import annotations

import hashlib
import logging
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile

from src.modules.documents.schemas.stored_file_info import (
    StoredFileInfo,
)

logger = logging.getLogger(__name__)


class StorageService:
    """
    Enterprise Storage Service.

    Responsibilities
    ----------------
    • Save uploaded files
    • Save raw bytes
    • Generate SHA-256 hash
    • Build file metadata
    • Delete files
    • Check file existence
    """

    BASE_STORAGE_PATH = Path("storage/documents")

    CHUNK_SIZE = 1024 * 1024  # 1 MB

    def __init__(self) -> None:

        self.BASE_STORAGE_PATH.mkdir(
            parents=True,
            exist_ok=True,
        )

    # ==========================================================
    # UploadFile
    # ==========================================================

    async def save_upload_file(
        self,
        file: UploadFile,
    ) -> StoredFileInfo:
        """
        Save a FastAPI UploadFile.
        """

        original_file_name = file.filename or "document"

        extension = Path(
            original_file_name
        ).suffix.lower()

        stored_file_name = (
            f"{uuid4().hex}{extension}"
        )

        file_path = (
            self.BASE_STORAGE_PATH
            / stored_file_name
        )

        logger.info(
            "Saving uploaded file: %s",
            original_file_name,
        )

        hasher = hashlib.sha256()

        try:

            with open(file_path, "wb") as buffer:

                while chunk := await file.read(
                    self.CHUNK_SIZE
                ):

                    hasher.update(chunk)

                    buffer.write(chunk)

            await file.seek(0)

            logger.info(
                "File saved successfully: %s",
                stored_file_name,
            )

            return self._build_metadata(
                original_file_name=original_file_name,
                stored_file_name=stored_file_name,
                file_path=file_path,
                mime_type=file.content_type,
                file_hash=hasher.hexdigest(),
            )

        except Exception:

            if file_path.exists():

                file_path.unlink()

            logger.exception(
                "Failed to save uploaded file."
            )

            raise

    # ==========================================================
    # Bytes
    # ==========================================================

    def save_bytes(
        self,
        *,
        data: bytes,
        original_file_name: str,
        mime_type: str,
    ) -> StoredFileInfo:
        """
        Save raw bytes from cloud providers.

        Used by:
        • Google Drive
        • OneDrive
        • Dropbox
        • SharePoint
        • Amazon S3
        """

        original_file_name = (
            original_file_name
            or "document"
        )

        extension = Path(
            original_file_name
        ).suffix.lower()

        stored_file_name = (
            f"{uuid4().hex}{extension}"
        )

        file_path = (
            self.BASE_STORAGE_PATH
            / stored_file_name
        )

        logger.info(
            "Saving document bytes: %s",
            original_file_name,
        )

        hasher = hashlib.sha256()

        hasher.update(data)

        try:

            with open(file_path, "wb") as buffer:

                buffer.write(data)

            logger.info(
                "File saved successfully: %s",
                stored_file_name,
            )

            return self._build_metadata(
                original_file_name=original_file_name,
                stored_file_name=stored_file_name,
                file_path=file_path,
                mime_type=mime_type,
                file_hash=hasher.hexdigest(),
            )

        except Exception:

            if file_path.exists():

                file_path.unlink()

            logger.exception(
                "Failed to save document bytes."
            )

            raise

    # ==========================================================
    # Metadata
    # ==========================================================

    def _build_metadata(
        self,
        *,
        original_file_name: str,
        stored_file_name: str,
        file_path: Path,
        mime_type: str | None,
        file_hash: str,
    ) -> StoredFileInfo:
        """
        Build stored file metadata.
        """

        return StoredFileInfo(
            original_file_name=original_file_name,
            stored_file_name=stored_file_name,
            file_path=str(file_path),
            file_extension=file_path.suffix.lower(),
            mime_type=mime_type,
            file_size=file_path.stat().st_size,
            file_hash=file_hash,
        )

    # ==========================================================
    # Delete
    # ==========================================================

    def delete_file(
        self,
        file_path: str,
    ) -> bool:
        """
        Delete a stored file.
        """

        path = Path(file_path)

        if not path.exists():

            logger.warning(
                "File not found: %s",
                file_path,
            )

            return False

        try:

            path.unlink()

            logger.info(
                "Deleted file: %s",
                file_path,
            )

            return True

        except Exception:

            logger.exception(
                "Failed to delete file: %s",
                file_path,
            )

            raise

    # ==========================================================
    # Exists
    # ==========================================================

    def file_exists(
        self,
        file_path: str,
    ) -> bool:
        """
        Check whether a file exists.
        """

        return Path(file_path).exists()

    # ==========================================================
    # Path
    # ==========================================================

    def get_file_path(
        self,
        stored_file_name: str,
    ) -> Path:
        """
        Get absolute storage path.
        """

        return (
            self.BASE_STORAGE_PATH
            / stored_file_name
        )