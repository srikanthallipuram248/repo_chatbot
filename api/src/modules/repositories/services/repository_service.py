from __future__ import annotations

from urllib.parse import urlparse
from uuid import UUID

from sqlalchemy.orm import Session
from src.modules.repositories.enums.repository_status import (
    RepositoryStatus,
)
from src.modules.repositories.models.repository_model import (
    RepositoryModel,
)
from src.modules.repositories.repositories.repository_repository import (
    RepositoryRepository,
)
from src.modules.repositories.schemas.repository_request import (
    RepositoryRequest,
)
from src.modules.repositories.schemas.repository_status_response import (
    RepositoryStatusResponse,
)
from src.modules.repositories.services.source_detector import (
    SourceDetector,
)






class RepositoryService:
    """
    Service responsible for repository lifecycle operations.
    """

    def __init__(
        self,
        db: Session,
    ):
        self.repository_repository = RepositoryRepository(db)


    def create_repository(
        self,
        request: RepositoryRequest,
    ) -> RepositoryModel:
        """
        Create a repository if it does not already exist.
        """

        source_url = str(request.source_url)

        existing = self.repository_repository.get_by_source_url(
            source_url,
        )

        if existing is not None:
            return existing

        repository = RepositoryModel(
            name=self._extract_name(
                source_url,
            ),
            source_url=source_url,
            source_type=SourceDetector.detect(
                source_url,
            ),
            status=RepositoryStatus.PENDING.value,
        )

        repository = self.repository_repository.create(
            repository,
        )

        return repository

    def list_repositories(
        self,
    ) -> list[RepositoryModel]:
        """
        Return all repositories.
        """

        return self.repository_repository.list()

    def get_repository(
        self,
        repository_id: UUID,
    ) -> RepositoryModel | None:
        """
        Return a repository by its identifier.
        """

        return self.repository_repository.get_by_id(
            repository_id,
        )

    def get_repository_status(
        self,
        repository_id: UUID,
    ) -> RepositoryStatusResponse | None:
        """
        Return the current repository processing status.
        """

        repository = self.repository_repository.get_by_id(
            repository_id,
        )

        if repository is None:
            return None

        progress_map = {
            RepositoryStatus.PENDING.value: 0,
            RepositoryStatus.CLONING.value: 20,
            RepositoryStatus.SCANNING.value: 40,
            RepositoryStatus.PARSING.value: 60,
            RepositoryStatus.INDEXING.value: 80,
            RepositoryStatus.COMPLETED.value: 100,
            RepositoryStatus.FAILED.value: 100,
        }

        step_map = {
            RepositoryStatus.PENDING.value:
                "Waiting to start",

            RepositoryStatus.CLONING.value:
                "Cloning repository",

            RepositoryStatus.SCANNING.value:
                "Scanning repository files",

            RepositoryStatus.PARSING.value:
                "Parsing source code",

            RepositoryStatus.INDEXING.value:
                "Generating embeddings and indexing",

            RepositoryStatus.COMPLETED.value:
                "Repository processing completed",

            RepositoryStatus.FAILED.value:
                "Repository processing failed",
        }

        return RepositoryStatusResponse(
            repository_id=repository.id,
            status=RepositoryStatus(repository.status),
            progress=progress_map.get(
                repository.status,
                0,
            ),
            current_step=step_map.get(
                repository.status,
                "",
            ),
        )
    def delete_repository(
        self,
        repository_id: UUID,
    ) -> bool:
        """
        Delete a repository.
        """

        repository = self.repository_repository.get_by_id(
            repository_id,
        )

        if repository is None:
            return False

        self.repository_repository.delete(
            repository,
        )

        return True

    @staticmethod
    def _extract_name(
        source_url: str,
    ) -> str:
        """
        Extract repository name from a repository URL or local path.
        """

        path = urlparse(source_url).path

        if path:
            name = path.rstrip("/").split("/")[-1]
        else:
            name = (
                source_url.rstrip("/\\")
                .split("/")[-1]
                .split("\\")[-1]
            )

        if name.endswith(".git"):
            name = name[:-4]

        return name