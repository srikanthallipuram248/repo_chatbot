from __future__ import annotations

from pydantic import BaseModel, Field


class GoogleDriveImportRequest(BaseModel):
    """
    Request to import Google Drive files into the knowledge base.
    """

    account_id: int = Field(
        ...,
        gt=0,
        description="Connected Google account ID",
    )

    file_ids: list[str] = Field(
        ...,
        min_length=1,
        description="Google Drive file IDs",
    )


class GoogleDriveSearchRequest(BaseModel):
    """
    Search Google Drive files.
    """

    account_id: int = Field(
        ...,
        gt=0,
    )

    keyword: str = Field(
        ...,
        min_length=1,
        max_length=255,
    )


class GoogleDriveSetDefaultRequest(BaseModel):
    """
    Set default Google account.
    """

    account_id: int = Field(
        ...,
        gt=0,
    )


class GoogleDriveDisconnectRequest(BaseModel):
    """
    Disconnect Google account.
    """

    account_id: int = Field(
        ...,
        gt=0,
    )