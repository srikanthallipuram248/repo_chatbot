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
    ) -> None:
        self.repository_repository = RepositoryRepository(
            db,
        )

    # ============================================================
    # Create
    # ============================================================

    def create_repository(
        self,
        request: RepositoryRequest,
    ) -> RepositoryModel:
        """
        Create a repository if it does not already exist.
        """

        source_url = str(
            request.source_url,
        )

        existing = (
            self.repository_repository.get_by_source_url(
                source_url,
            )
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
            progress=0,
            current_step="Waiting to start",
        )

        return self.repository_repository.create(
            repository,
        )

    # ============================================================
    # List
    # ============================================================

    def list_repositories(
        self,
    ) -> list[RepositoryModel]:
        """
        Return all repositories.
        """

        return self.repository_repository.list()

    # ============================================================
    # Get Repository
    # ============================================================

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

    # ============================================================
    # Repository Status
    # ============================================================

    def get_repository_status(
        self,
        repository_id: UUID,
    ) -> RepositoryStatusResponse | None:
        """
        Return the current repository processing status.

        Progress and current_step are read directly from the
        repository record instead of being calculated from the
        lifecycle status.
        """

        repository = self.repository_repository.get_by_id(
            repository_id,
        )

        if repository is None:
            return None

        try:
            status = RepositoryStatus(
                repository.status,
            )
        except ValueError:
            status = RepositoryStatus.FAILED

        return RepositoryStatusResponse(
            repository_id=repository.id,
            status=status,
            progress=max(
                0,
                min(
                    100,
                    repository.progress,
                ),
            ),
            current_step=(
                repository.current_step
                or ""
            ),
        )

    # ============================================================
    # Delete
    # ============================================================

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

    # ============================================================
    # Helpers
    # ============================================================

    @staticmethod
    def _extract_name(
        source_url: str,
    ) -> str:
        """
        Extract repository name from a repository URL or local path.
        """

        path = urlparse(
            source_url,
        ).path

        if path:
            name = (
                path
                .rstrip("/")
                .split("/")[-1]
            )
        else:
            name = (
                source_url
                .rstrip("/\\")
                .split("/")[-1]
                .split("\\")[-1]
            )

        if name.endswith(".git"):
            name = name[:-4]

        return name