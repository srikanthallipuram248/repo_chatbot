from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel

from src.modules.repositories.enums.repository_status import (
    RepositoryStatus,
)


class RepositoryStatusResponse(BaseModel):
    """
    Repository processing status response.
    """

    repository_id: UUID

    status: RepositoryStatus

    progress: int = 0

    current_step: str = ""