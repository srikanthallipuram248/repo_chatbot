from __future__ import annotations

from uuid import UUID

from sqlalchemy.orm import Session

from src.modules.repositories.repositories.repository_analysis_repository import (
    RepositoryAnalysisRepository,
)
from src.modules.repositories.repositories.repository_file_repository import (
    RepositoryFileRepository,
)
from src.modules.repositories.repositories.repository_repository import (
    RepositoryRepository,
)
from src.modules.repositories.schemas.repository_dashboard_response import (
    FileSummaryResponse,
    RepositoryDashboardResponse,
    RepositoryInfoResponse,
)


class RepositoryDashboardService:
    """
    Repository Dashboard Service.

    Responsible for retrieving repository dashboard data.
    """

    def __init__(
        self,
        db: Session,
    ):
        self.repository_repository = RepositoryRepository(db)
        self.file_repository = RepositoryFileRepository(db)
        self.analysis_repository = RepositoryAnalysisRepository(db)

    def get_dashboard(
        self,
        repository_id: UUID,
    ) -> RepositoryDashboardResponse:
        """
        Get repository dashboard.

        Returns:
            RepositoryDashboardResponse
        """

        repository = self.repository_repository.get_by_id(
            repository_id
        )

        if repository is None:
            raise ValueError(
                "Repository not found."
            )

        analysis = self.analysis_repository.get_by_repository_id(
            repository_id
        )

        files = self.file_repository.get_by_repository_id(
            repository_id
        )

        analysis_data = {}
        summary = None

        if analysis is not None:
            analysis_data = analysis.analysis or {}
            summary = analysis.ai_summary

        return RepositoryDashboardResponse(
            repository=RepositoryInfoResponse(
                id=repository.id,
                name=repository.name,
                branch=getattr(
                    repository,
                    "default_branch",
                    None,
                ),
                status=(
                    repository.status.value
                    if hasattr(repository.status, "value")
                    else str(repository.status)
                ),
                source=(
                    repository.source.value
                    if hasattr(repository.source, "value")
                    else str(repository.source)
                ),
                url=repository.url,
            ),
            summary=summary,
            statistics=analysis_data.get(
                "statistics",
                {},
            ),
            languages=analysis_data.get(
                "languages",
                {},
            ),
            frameworks=analysis_data.get(
                "frameworks",
                {},
            ),
            architecture=analysis_data.get(
                "architecture",
                {},
            ),
            dependencies=analysis_data.get(
                "dependencies",
                {},
            ),
            health=analysis_data.get(
                "health",
                {},
            ),
            files=FileSummaryResponse(
                count=len(files),
            ),
        )