from __future__ import annotations

from typing import Any
from uuid import UUID

from pydantic import BaseModel
from pydantic import ConfigDict

from src.modules.repositories.enums.repository_status import (
    RepositoryStatus,
)


class RepositoryInfoResponse(BaseModel):
    """
    Repository information.
    """

    model_config = ConfigDict(
        from_attributes=True,
    )

    id: UUID

    name: str

    branch: str | None = None

    status: RepositoryStatus

    source: str

    url: str | None = None


class FileSummaryResponse(BaseModel):
    """
    Repository file summary.
    """

    model_config = ConfigDict(
        from_attributes=True,
    )

    count: int


class RepositoryDashboardResponse(BaseModel):
    """
    Repository dashboard response.
    """

    model_config = ConfigDict(
        from_attributes=True,
    )

    repository: RepositoryInfoResponse

    summary: str | None = None

    statistics: dict[str, Any]

    languages: dict[str, Any]

    frameworks: dict[str, Any]

    architecture: dict[str, Any]

    dependencies: dict[str, Any]

    health: dict[str, Any]

    files: FileSummaryResponse