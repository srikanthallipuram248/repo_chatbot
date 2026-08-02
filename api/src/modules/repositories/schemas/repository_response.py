from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel
from pydantic import ConfigDict
from pydantic import computed_field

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

    @computed_field
    @property
    def repositoryId(self) -> UUID:
        return self.id

    @computed_field
    @property
    def message(self) -> str:
        messages = {
            RepositoryStatus.PENDING:
                "Repository queued for processing.",

            RepositoryStatus.CLONING:
                "Cloning repository...",

            RepositoryStatus.SCANNING:
                "Scanning repository files...",

            RepositoryStatus.PARSING:
                "Parsing source code...",

            RepositoryStatus.INDEXING:
                "Generating embeddings and indexing...",

            RepositoryStatus.COMPLETED:
                "Repository processing completed.",

            RepositoryStatus.FAILED:
                "Repository processing failed.",
        }

        return messages.get(
            self.status,
            "",
        )