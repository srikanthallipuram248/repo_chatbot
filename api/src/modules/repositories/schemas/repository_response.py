from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel, ConfigDict

from src.modules.repositories.enums.repository_source import (
    RepositorySource,
)
from src.modules.repositories.enums.repository_status import (
    RepositoryStatus,
)


class RepositoryResponse(BaseModel):
    """
    Repository response model.
    """

    model_config = ConfigDict(
        from_attributes=True,
    )

    id: UUID

    name: str

    source_type: RepositorySource

    source_url: str

    status: RepositoryStatus