from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class GoogleDriveAccountResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int

    email: str

    display_name: str | None

    is_default: bool

    is_active: bool

    created_at: datetime


class GoogleDriveFileResponse(BaseModel):

    id: str

    name: str

    mime_type: str

    size: int | None = None

    modified_time: datetime | None = None

    web_view_link: str | None = None

    icon_link: str | None = None

    thumbnail_link: str | None = None

    is_folder: bool


class GoogleDriveFileListResponse(BaseModel):

    files: list[GoogleDriveFileResponse]

    next_page_token: str | None = None


class GoogleDriveImportResponse(BaseModel):

    imported_documents: int

    failed_documents: int

    message: str


class GoogleDriveMessageResponse(BaseModel):

    success: bool

    message: str