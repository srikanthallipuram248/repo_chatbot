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
    ArchitectureResponse,
    FileSummaryResponse,
    HealthResponse,
    LanguageItemResponse,
    LanguagesResponse,
    RepositoryDashboardResponse,
    RepositoryInfoResponse,
    StatisticsResponse,
)

logger = get_logger(__name__)


class RepositoryDashboardService:
    """
    Repository Dashboard Service.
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

        logger.info(
            "Loading dashboard for repository %s",
            repository_id,
        )

        started = time.perf_counter()

        print("\n========== REPOSITORY DASHBOARD ==========")
        print("Repository ID :", repository_id)
        print("Loading Dashboard...")
        print("==========================================\n")

        repository = self.repository_repository.get_by_id(
            repository_id,
        )

        print("Repository :", repository.name if repository else "Not Found")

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

        print(
            "Analysis Found :",
            "Yes" if analysis else "No",
        )

        files = self.file_repository.get_by_repository_id(
            repository_id,
        )

        print("Repository Files :", len(files))

        analysis_data = (
            analysis.analysis
            if analysis and analysis.analysis
            else {}
        )

        summary = (
            analysis.ai_summary
            if analysis
            else None
        )

        statistics_raw = analysis_data.get(
            "statistics",
            {},
        )

        languages_raw = analysis_data.get(
            "languages",
            {},
        )

        architecture_raw = analysis_data.get(
            "architecture",
            {},
        )

        health_raw = analysis_data.get(
            "health",
            {},
        )

        statistics = StatisticsResponse(
            total_files=statistics_raw.get(
                "files",
                0,
            ),
            total_directories=statistics_raw.get(
                "directories",
                0,
            ),
            total_lines=statistics_raw.get(
                "lines_of_code",
                0,
            ),
            total_classes=statistics_raw.get(
                "classes",
                0,
            ),
            total_functions=statistics_raw.get(
                "functions",
                0,
            ),
            total_apis=statistics_raw.get(
                "apis",
                0,
            ),
            test_files=statistics_raw.get(
                "test_files",
                0,
            ),
            source_files=statistics_raw.get(
                "source_files",
                0,
            ),
            config_files=statistics_raw.get(
                "config_files",
                0,
            ),
            documentation_files=statistics_raw.get(
                "documentation_files",
                0,
            ),
            empty_files=statistics_raw.get(
                "empty_files",
                0,
            ),
            total_size_bytes=statistics_raw.get(
                "total_size_bytes",
                0,
            ),
            average_file_size_bytes=statistics_raw.get(
                "average_file_size_bytes",
                0,
            ),
            average_lines_per_file=statistics_raw.get(
                "average_lines_per_file",
                0,
            ),
            largest_file=statistics_raw.get(
                "largest_file",
            ),
            largest_file_size_bytes=statistics_raw.get(
                "largest_file_size_bytes",
                0,
            ),
            primary_language=statistics_raw.get(
                "primary_language",
            ),
            controllers=statistics_raw.get(
                "controllers",
                0,
            ),

            services=statistics_raw.get(
                "services",
                0,
            ),

            models=statistics_raw.get(
                "models",
                0,
            ),

            routes=statistics_raw.get(
                "routes",
                0,
            ),

            middlewares=statistics_raw.get(
                "middlewares",
                0,
            ),

            components=statistics_raw.get(
                "components",
                0,
            ),

            views=statistics_raw.get(
                "views",
                0,
            ),
        )

        print("\n========== STATISTICS ==========")
        print("Files       :", statistics.total_files)
        print("Directories :", statistics.total_directories)
        print("Classes     :", statistics.total_classes)
        print("Functions   :", statistics.total_functions)
        print("APIs        :", statistics.total_apis)
        print("LOC         :", statistics.total_lines)
        print("================================\n")

        language_items = [
            LanguageItemResponse(
                language=item.get(
                    "language",
                    "",
                ),
                files=item.get(
                    "files",
                    0,
                ),
                percentage=item.get(
                    "percentage",
                    0,
                ),
            )
            for item in languages_raw.get(
                "languages",
                [],
            )
        ]

        languages = LanguagesResponse(
            total_languages=languages_raw.get(
                "total_languages",
                0,
            ),
            primary_language=languages_raw.get(
                "primary_language",
            ),
            secondary_language=languages_raw.get(
                "secondary_language",
            ),
            has_multiple_languages=languages_raw.get(
                "has_multiple_languages",
                False,
            ),
            known_languages=languages_raw.get(
                "known_languages",
                0,
            ),
            unknown_files=languages_raw.get(
                "unknown_files",
                0,
            ),
            languages=language_items,
        )
        print("\n========== LANGUAGES ==========")
        print("Primary :", languages.primary_language)
        print("Total   :", languages.total_languages)

        for item in language_items:
            print(
                f"{item.language} -> {item.files} files ({item.percentage}%)"
            )

        print("================================\n")

        architecture = ArchitectureResponse(
            architecture=architecture_raw.get("architecture", "Unknown"),
            total_directories=architecture_raw.get("total_directories", 0),
            top_level_directories=architecture_raw.get(
                "top_level_directories",
                [],
            ),
            directory_depth=architecture_raw.get(
                "directory_depth",
                0,
            ),
            largest_directories=architecture_raw.get(
                "largest_directories",
                {},
            ),
            leaf_directories=architecture_raw.get(
                "leaf_directories",
                0,
            ),
            average_directory_depth=architecture_raw.get(
                "average_directory_depth",
                0,
            ),
            has_source_directory=architecture_raw.get(
                "has_source_directory",
                False,
            ),
            has_test_directory=architecture_raw.get(
                "has_test_directory",
                False,
            ),
            has_documentation_directory=architecture_raw.get(
                "has_documentation_directory",
                False,
            ),
            has_configuration_directory=architecture_raw.get(
                "has_configuration_directory",
                False,
            ),
            monorepo=architecture_raw.get(
                "monorepo",
                False,
            ),
            layered_structure=architecture_raw.get(
                "layered_structure",
                False,
            ),
            package_manager_directories=architecture_raw.get(
                "package_manager_directories",
                [],
            ),
            root_directories=architecture_raw.get(
                "root_directories",
                0,
            ),
        )

        print("\n========== ARCHITECTURE ==========")
        print("Architecture :", architecture.architecture)
        print("Directories  :", architecture.total_directories)
        print("Depth        :", architecture.directory_depth)
        print("==================================\n")

        health = HealthResponse(
            health_score=health_raw.get(
                "health_score",
                0,
            ),
            documentation_files=health_raw.get(
                "documentation_files",
                0,
            ),
            documentation_coverage=health_raw.get(
                "documentation_coverage",
                0,
            ),
            todo_count=health_raw.get(
                "todo_count",
                0,
            ),
            large_files=health_raw.get(
                "large_files",
                0,
            ),
            empty_files=health_raw.get(
                "empty_files",
                0,
            ),
            source_files=health_raw.get(
                "source_files",
                0,
            ),
            documented_source_files=health_raw.get(
                "documented_source_files",
                0,
            ),
            config_files=health_raw.get(
                "config_files",
                0,
            ),
            has_readme=health_raw.get(
                "has_readme",
                False,
            ),
            has_license=health_raw.get(
                "has_license",
                False,
            ),
            has_ci=health_raw.get(
                "has_ci",
                False,
            ),
            hidden_files=health_raw.get(
                "hidden_files",
                0,
            ),
            binary_files=health_raw.get(
                "binary_files",
                0,
            ),
            average_file_size=health_raw.get(
                "average_file_size",
                0,
            ),
            largest_file_size=health_raw.get(
                "largest_file_size",
                0,
            ),
            has_gitignore=health_raw.get(
                "has_gitignore",
                False,
            ),
            has_docker=health_raw.get(
                "has_docker",
                False,
            ),
            has_editorconfig=health_raw.get(
                "has_editorconfig",
                False,
            ),
        )

        print("\n========== HEALTH ==========")
        print("Score        :", health.health_score)
        print("README       :", health.has_readme)
        print("Docker       :", health.has_docker)
        print("Git Ignore   :", health.has_gitignore)
        print("License      :", health.has_license)
        print("================================\n")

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
            statistics=statistics,
            languages=languages,
            frameworks=analysis_data.get(
                "frameworks",
                {},
            ),
            architecture=architecture,
            dependencies=analysis_data.get(
                "dependencies",
                {},
            ),
            health=health,
            files=FileSummaryResponse(
                count=len(files),
                recent_files=[
                    {
                        "path": file.path,
                        "language": file.language or "Unknown",
                        "last_modified": (
                            file.updated_at.isoformat()
                            if hasattr(file, "updated_at") and file.updated_at
                            else ""
                        ),
                        "size": getattr(file, "size", 0),
                    }
                    for file in files[:10]
                ],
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
            (time.perf_counter() - started)
            * 1000,
        )

        print("\n========== DASHBOARD SUMMARY ==========")
        print("Repository :", repository.name)
        print("Files      :", len(files))
        print("Frameworks :", len(analysis_data.get("frameworks", {})))
        print(
            "Dependencies :",
            len(analysis_data.get("dependencies", {}))
        )
        print("Dashboard Generated Successfully")
        print("=======================================\n")

        return response