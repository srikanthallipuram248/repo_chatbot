from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel


class RepositoryFileResponse(BaseModel):

    repository_id: UUID

    path: str

    language: str

    extension: str

    content: str