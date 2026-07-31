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
    Google Drive API Service.

    Responsibilities
    ----------------
    - List files
    - Search files
    - Read metadata
    - Download files (Part 2)
    - Export Google Workspace files (Part 2)
    """

    def __init__(
        self,
        auth_service: GoogleDriveAuthService,
    ):
        self.auth_service = auth_service
        self.client = httpx.Client(timeout=60)
    
    
    def close(self) -> None:
        """Close the underlying HTTP client."""
        self.client.close()
        
    def is_folder(
        self,
        mime_type: str,
    ) -> bool:
        return (
            mime_type
            == "application/vnd.google-apps.folder"
        )

    # ==========================================================
    # Internal
    # ==========================================================

    def _headers(
        self,
        account_id: int,
    ) -> dict[str, str]:

        token = self.auth_service.get_valid_access_token(
            account_id
        )

        return {
            "Authorization": f"Bearer {token}",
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

        params = {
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

        keyword = keyword.replace("'", "\\'")
        params = {
            "pageSize": page_size,
            "fields": (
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

        return response.json()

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
        
        
    
    def download_file(
        self,
        account_id: int,
        file_id: str,
    ) -> bytes:
        """
        Download a binary file from Google Drive.

        Examples:
        - PDF
        - DOCX
        - PPTX
        - XLSX
        - TXT
        - CSV
        """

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
    
    
    def export_google_workspace_file(
        self,
        account_id: int,
        file_id: str,
        mime_type: str,
    ) -> bytes:
        """
        Export Google Docs/Sheets/Slides.
        """

        response = self.client.get(
            f"{GOOGLE_DRIVE_API}/files/{file_id}/export",
            headers=self._headers(account_id),
            params={
                "mimeType": mime_type,
                "supportsAllDrives": True,
            }
        )

        response.raise_for_status()

        return response.content
    
    def is_google_workspace_file(
        self,
        mime_type: str,
    ) -> bool:

        return (
            mime_type.startswith(
                "application/vnd.google-apps."
            )
            and not self.is_folder(mime_type)
        )
        
        
    
    def get_file_bytes(
        self,
        account_id: int,
        file_id: str,
    ) -> tuple[
        bytes,
        dict[str, Any],
    ]:
        """
        Download a file from Google Drive.

        Returns
        -------
        tuple(bytes, metadata)

        Notes
        -----
        Google Workspace files are exported into a supported format.
        The returned metadata name is updated with the exported extension.
        """

        metadata = self.get_file_metadata(
            account_id=account_id,
            file_id=file_id,
        )

        mime_type = metadata["mimeType"]

        if self.is_folder(mime_type):
            raise ValueError(
                "Folders cannot be downloaded."
            )

        if self.is_google_workspace_file(mime_type):

            export_type = GOOGLE_EXPORT_TYPES.get(mime_type)

            if export_type is None:
                raise ValueError(
                    f"Unsupported Google Workspace file type: {mime_type}"
                )

            data = self.export_google_workspace_file(
                account_id=account_id,
                file_id=file_id,
                mime_type=export_type,
            )

            extension_map = {
                "application/pdf": ".pdf",
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document": ".docx",
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": ".xlsx",
                "application/vnd.openxmlformats-officedocument.presentationml.presentation": ".pptx",
                "text/plain": ".txt",
            }

            extension = extension_map.get(export_type)

            if extension and not metadata["name"].lower().endswith(extension):
                metadata["name"] = metadata["name"] + extension

            metadata["mimeType"] = export_type

        else:

            data = self.download_file(
                account_id=account_id,
                file_id=file_id,
            )

        return data, metadata
    
    
    def download_to_path(
        self,
        account_id: int,
        file_id: str,
        output_path: str,
    ) -> Path:

        data, _ = self.get_file_bytes(
            account_id,
            file_id,
        )

        path = Path(output_path)

        path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        path.write_bytes(data)

        return path