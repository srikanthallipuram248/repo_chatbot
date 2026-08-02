from __future__ import annotations

import time
from uuid import UUID

from sqlalchemy.orm import Session

from src.core.logging import get_logger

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

logger = get_logger(__name__)


class RepositoryDashboardService:
    """
    Repository Dashboard Service.

    Responsibilities
    ----------------
    - Load repository information
    - Load repository analysis
    - Load repository file statistics
    - Build dashboard response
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
        Return repository dashboard information.
        """

        logger.info(
            "Loading dashboard for repository %s",
            repository_id,
        )

        started = time.perf_counter()

        repository = self.repository_repository.get_by_id(
            repository_id,
        )

        if repository is None:

            logger.warning(
                "Repository not found: %s",
                repository_id,
            )

            raise ValueError(
                "Repository not found."
            )

        analysis = self.analysis_repository.get_by_repository_id(
            repository_id,
        )

        files = self.file_repository.get_by_repository_id(
            repository_id,
        )

        analysis_data: dict = {}
        summary: str | None = None

        if analysis is not None:

            analysis_data = analysis.analysis or {}
            summary = analysis.ai_summary

        response = RepositoryDashboardResponse(
            repository=RepositoryInfoResponse(
                id=repository.id,
                name=repository.name,
                branch=repository.branch,
                status=repository.status,
                source=repository.source_type,
                url=repository.source_url,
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

        logger.info(
            (
                "Dashboard loaded | "
                "repository=%s "
                "files=%d "
                "analysis=%s "
                "time=%.2f ms"
            ),
            repository.name,
            len(files),
            analysis is not None,
            (time.perf_counter() - started) * 1000,
        )

        return response