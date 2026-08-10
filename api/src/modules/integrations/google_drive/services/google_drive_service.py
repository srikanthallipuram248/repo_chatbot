from __future__ import annotations

from pathlib import Path
from typing import Any

import httpx

from src.modules.integrations.google_drive.constants import (
    GOOGLE_DRIVE_API,
    GOOGLE_EXPORT_TYPES,
)
from src.modules.integrations.google_drive.services.google_drive_auth_service import (
    GoogleDriveAuthService,
)


class GoogleDriveService:
    """
    Generic Google Drive API service.

    Responsibilities
    ----------------
    - List files
    - Search files
    - Read file metadata
    - Download binary files
    - Export Google Workspace files
    - Return normalized file bytes + metadata
    - Persist downloaded files to disk when required

    This service does NOT:
    - create database documents
    - chunk documents
    - generate embeddings
    - write to Qdrant
    - answer chat questions

    Those responsibilities belong to the document processing/indexing
    pipeline.
    """

    # ==========================================================
    # Initialization
    # ==========================================================

    def __init__(
        self,
        auth_service: GoogleDriveAuthService,
    ) -> None:

        self.auth_service = auth_service

        self.client = httpx.Client(
            timeout=60.0,
            follow_redirects=True,
        )

    # ==========================================================
    # Generic Capability Contract
    # ==========================================================

    def _resolve_account_id(
        self,
        *,
        user_id: int | None = None,
        account_id: int | None = None,
    ) -> int:
        """
        Resolve the Drive account used by a generic request.

        Explicit account_id has priority. Otherwise the active default
        account belonging to user_id is resolved by the authentication
        service.

        Account selection is deliberately kept outside the router and
        outside the HTTP implementation.
        """

        if account_id is not None:
            return int(account_id)

        if user_id is None:
            raise ValueError(
                "Google Drive requires either account_id or user_id."
            )

        account = self.auth_service.get_default_account(
            user_id,
        )

        if account is None:
            raise ValueError(
                "No active default Google Drive account is connected."
            )

        return int(account.id)

    def search(
        self,
        *,
        query: str,
        user_id: int | None = None,
        account_id: int | None = None,
        page_size: int = 100,
    ) -> dict[str, Any]:
        """
        Generic search capability used by the knowledge router.
        """

        resolved_account_id = self._resolve_account_id(
            user_id=user_id,
            account_id=account_id,
        )

        return self.search_files(
            account_id=resolved_account_id,
            keyword=query,
            page_size=page_size,
        )

    def list(
        self,
        *,
        user_id: int | None = None,
        account_id: int | None = None,
        folder_id: str = "root",
        page_size: int = 100,
        page_token: str | None = None,
    ) -> dict[str, Any]:
        """
        Generic list capability used by the knowledge router.
        """

        resolved_account_id = self._resolve_account_id(
            user_id=user_id,
            account_id=account_id,
        )

        return self.list_files(
            account_id=resolved_account_id,
            folder_id=folder_id,
            page_size=page_size,
            page_token=page_token,
        )

    def get(
        self,
        *,
        file_id: str,
        user_id: int | None = None,
        account_id: int | None = None,
    ) -> dict[str, Any]:
        """
        Generic metadata/read-reference capability.
        """

        resolved_account_id = self._resolve_account_id(
            user_id=user_id,
            account_id=account_id,
        )

        return self.get_file(
            account_id=resolved_account_id,
            file_id=file_id,
        )

    def read(
        self,
        *,
        file_id: str,
        user_id: int | None = None,
        account_id: int | None = None,
    ) -> tuple[bytes | None, dict[str, Any]]:
        """
        Generic binary/content retrieval capability.

        Text extraction and indexing remain separate responsibilities.
        """

        resolved_account_id = self._resolve_account_id(
            user_id=user_id,
            account_id=account_id,
        )

        return self.get_file_bytes(
            account_id=resolved_account_id,
            file_id=file_id,
        )

    # ==========================================================
    # Lifecycle
    # ==========================================================

    def close(self) -> None:
        """Close the underlying HTTP client."""

        self.client.close()

    # ==========================================================
    # File Type Helpers
    # ==========================================================

    @staticmethod
    def is_folder(
        mime_type: str,
    ) -> bool:
        return (
            mime_type
            == "application/vnd.google-apps.folder"
        )

    @classmethod
    def is_google_workspace_file(
        cls,
        mime_type: str,
    ) -> bool:

        return (
            mime_type.startswith(
                "application/vnd.google-apps."
            )
            and not cls.is_folder(
                mime_type
            )
        )

    # ==========================================================
    # Authentication
    # ==========================================================

    def _headers(
        self,
        account_id: int,
    ) -> dict[str, str]:

        token = (
            self.auth_service
            .get_valid_access_token(
                account_id
            )
        )

        if not token:
            raise RuntimeError(
                "Unable to obtain a valid Google Drive access token."
            )

        return {
            "Authorization": f"Bearer {token}",
            "Accept": "application/json",
        }

    # ==========================================================
    # List Files
    # ==========================================================

    def list_files(
        self,
        account_id: int,
        *,
        page_size: int = 100,
        page_token: str | None = None,
        folder_id: str = "root",
    ) -> dict[str, Any]:

        page_size = max(
            1,
            min(page_size, 1000),
        )

        params: dict[str, Any] = {
            "pageSize": page_size,
            "fields": (
                "nextPageToken,"
                "files("
                "id,"
                "name,"
                "mimeType,"
                "size,"
                "createdTime,"
                "modifiedTime,"
                "iconLink,"
                "thumbnailLink,"
                "webViewLink,"
                "parents"
                ")"
            ),
            "orderBy": "folder,name",
            "q": (
                f"'{folder_id}' in parents "
                "and trashed=false"
            ),
            "supportsAllDrives": True,
            "includeItemsFromAllDrives": True,
        }

        if page_token:
            params["pageToken"] = page_token

        response = self.client.get(
            f"{GOOGLE_DRIVE_API}/files",
            headers=self._headers(account_id),
            params=params,
        )

        response.raise_for_status()

        return response.json()

    # ==========================================================
    # Search Files
    # ==========================================================

    def search_files(
        self,
        account_id: int,
        keyword: str,
        *,
        page_size: int = 100,
    ) -> dict[str, Any]:

        keyword = (
            keyword
            .strip()
            .replace("'", "\\'")
        )

        if not keyword:
            return {
                "files": [],
            }

        page_size = max(
            1,
            min(page_size, 1000),
        )

        params: dict[str, Any] = {
            "pageSize": page_size,
            "fields": (
                "nextPageToken,"
                "files("
                "id,"
                "name,"
                "mimeType,"
                "size,"
                "createdTime,"
                "modifiedTime,"
                "iconLink,"
                "thumbnailLink,"
                "webViewLink,"
                "parents"
                ")"
            ),
            "q": (
                "trashed=false "
                f"and name contains '{keyword}'"
            ),
            "orderBy": "folder,name",
            "supportsAllDrives": True,
            "includeItemsFromAllDrives": True,
        }

        response = self.client.get(
            f"{GOOGLE_DRIVE_API}/files",
            headers=self._headers(account_id),
            params=params,
        )

        response.raise_for_status()

        return response.json()

    # ==========================================================
    # File Metadata
    # ==========================================================

    def get_file_metadata(
        self,
        account_id: int,
        file_id: str,
    ) -> dict[str, Any]:

        if not file_id:
            raise ValueError(
                "Google Drive file_id is required."
            )

        response = self.client.get(
            f"{GOOGLE_DRIVE_API}/files/{file_id}",
            headers=self._headers(account_id),
            params={
                "fields": (
                    "id,"
                    "name,"
                    "mimeType,"
                    "size,"
                    "createdTime,"
                    "modifiedTime,"
                    "parents,"
                    "owners,"
                    "iconLink,"
                    "thumbnailLink,"
                    "webViewLink"
                ),
                "supportsAllDrives": True,
            },
        )

        response.raise_for_status()

        metadata = response.json()

        if not metadata.get("id"):
            raise RuntimeError(
                "Google Drive returned file metadata without an ID."
            )

        return metadata

    # ==========================================================
    # Get Single File
    # ==========================================================

    def get_file(
        self,
        account_id: int,
        file_id: str,
    ) -> dict[str, Any]:

        return self.get_file_metadata(
            account_id=account_id,
            file_id=file_id,
        )

    # ==========================================================
    # Download Binary File
    # ==========================================================

    def download_file(
        self,
        account_id: int,
        file_id: str,
    ) -> bytes:
        """
        Download a normal binary file from Google Drive.

        Examples
        --------
        PDF
        DOCX
        PPTX
        XLSX
        CSV
        TXT
        Images
        """

        if not file_id:
            raise ValueError(
                "Google Drive file_id is required."
            )

        response = self.client.get(
            f"{GOOGLE_DRIVE_API}/files/{file_id}",
            headers=self._headers(account_id),
            params={
                "alt": "media",
                "supportsAllDrives": True,
            },
        )

        response.raise_for_status()

        return response.content

    # ==========================================================
    # Export Google Workspace File
    # ==========================================================

    def export_google_workspace_file(
        self,
        account_id: int,
        file_id: str,
        mime_type: str,
    ) -> bytes:
        """
        Export Google Docs / Sheets / Slides into a supported
        downloadable MIME type.
        """

        if not file_id:
            raise ValueError(
                "Google Drive file_id is required."
            )

        if not mime_type:
            raise ValueError(
                "Export MIME type is required."
            )

        response = self.client.get(
            f"{GOOGLE_DRIVE_API}/files/{file_id}/export",
            headers=self._headers(account_id),
            params={
                "mimeType": mime_type,
            },
        )

        response.raise_for_status()

        return response.content

    # ==========================================================
    # Extension Mapping
    # ==========================================================

    @staticmethod
    def _extension_for_mime_type(
        mime_type: str,
    ) -> str | None:

        return {
            "application/pdf": ".pdf",

            (
                "application/"
                "vnd.openxmlformats-officedocument."
                "wordprocessingml.document"
            ): ".docx",

            (
                "application/"
                "vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            ): ".xlsx",

            (
                "application/"
                "vnd.openxmlformats-officedocument."
                "presentationml.presentation"
            ): ".pptx",

            "text/plain": ".txt",

            "text/csv": ".csv",
        }.get(mime_type)

    # ==========================================================
    # Normalize Exported Metadata
    # ==========================================================

    @classmethod
    def _normalize_export_metadata(
        cls,
        metadata: dict[str, Any],
        export_mime_type: str,
    ) -> dict[str, Any]:

        normalized = dict(metadata)

        original_name = (
            str(
                normalized.get(
                    "name",
                    "google-drive-file",
                )
            )
            .strip()
        )

        extension = (
            cls._extension_for_mime_type(
                export_mime_type
            )
        )

        if (
            extension
            and not original_name.lower().endswith(
                extension
            )
        ):
            normalized["name"] = (
                f"{original_name}{extension}"
            )

        normalized["mimeType"] = (
            export_mime_type
        )

        return normalized

    # ==========================================================
    # Get File Bytes
    # ==========================================================

    def get_file_bytes(
        self,
        account_id: int,
        file_id: str,
    ) -> tuple[
        bytes | None,
        dict[str, Any],
    ]:
        """
        Resolve a Google Drive file into bytes + normalized metadata.

        Normal files
            ↓
        Drive media download

        Google Docs / Sheets / Slides
            ↓
        Google export API
            ↓
        Supported MIME format

        Folders
            ↓
        No bytes
        """

        metadata = self.get_file_metadata(
            account_id=account_id,
            file_id=file_id,
        )

        mime_type = (
            str(
                metadata.get(
                    "mimeType",
                    "",
                )
            )
        )

        # ------------------------------------------------------
        # Folder
        # ------------------------------------------------------

        if self.is_folder(
            mime_type
        ):
            return None, metadata

        # ------------------------------------------------------
        # Google Workspace
        # ------------------------------------------------------

        if self.is_google_workspace_file(
            mime_type
        ):

            export_type = (
                GOOGLE_EXPORT_TYPES.get(
                    mime_type
                )
            )

            if not export_type:
                raise ValueError(
                    "Unsupported Google Workspace "
                    f"file type: {mime_type}"
                )

            data = (
                self.export_google_workspace_file(
                    account_id=account_id,
                    file_id=file_id,
                    mime_type=export_type,
                )
            )

            metadata = (
                self._normalize_export_metadata(
                    metadata,
                    export_type,
                )
            )

            return data, metadata

        # ------------------------------------------------------
        # Normal binary file
        # ------------------------------------------------------

        data = self.download_file(
            account_id=account_id,
            file_id=file_id,
        )

        return data, metadata

    # ==========================================================
    # Download To Path
    # ==========================================================

    def download_to_path(
        self,
        account_id: int,
        file_id: str,
        output_path: str,
    ) -> Path:
        """
        Download/import a Drive file to a local path.

        Folders cannot be downloaded as files.
        """

        data, metadata = self.get_file_bytes(
            account_id=account_id,
            file_id=file_id,
        )

        if data is None:
            raise ValueError(
                "The selected Google Drive item is a folder "
                "and cannot be downloaded as a document."
            )

        path = Path(
            output_path
        )

        path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        path.write_bytes(
            data
        )

        return path