from __future__ import annotations

from typing import Any
from uuid import UUID

from pydantic import BaseModel
from pydantic import ConfigDict

from src.modules.repositories.enums.repository_status import (
    RepositoryStatus,
)


class RepositoryInfoResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
    )

    id: UUID
    name: str
    branch: str | None = None
    status: RepositoryStatus
    source: str
    url: str | None = None


# --------------------------------------------------------
# Statistics
# --------------------------------------------------------

class StatisticsResponse(BaseModel):

    total_files: int = 0
    total_directories: int = 0
    total_lines: int = 0

    total_classes: int = 0
    total_functions: int = 0
    total_apis: int = 0

    test_files: int = 0
    source_files: int = 0
    config_files: int = 0
    documentation_files: int = 0
    empty_files: int = 0

    total_size_bytes: int = 0
    average_file_size_bytes: float = 0
    average_lines_per_file: float = 0

    largest_file: str | None = None
    largest_file_size_bytes: int = 0

    primary_language: str | None = None

    controllers: int = 0
    services: int = 0
    models: int = 0
    routes: int = 0
    middlewares: int = 0
    components: int = 0
    views: int = 0


# --------------------------------------------------------
# Languages
# --------------------------------------------------------

class LanguageItemResponse(BaseModel):
    language: str
    files: int
    percentage: float


class LanguagesResponse(BaseModel):
    total_languages: int = 0
    primary_language: str | None = None
    secondary_language: str | None = None
    has_multiple_languages: bool = False
    known_languages: int = 0
    unknown_files: int = 0

    languages: list[LanguageItemResponse] = []


# --------------------------------------------------------
# Architecture
# --------------------------------------------------------

class ArchitectureResponse(BaseModel):
    architecture: str

    total_directories: int

    top_level_directories: list[str]

    directory_depth: int

    largest_directories: dict[str, int]

    leaf_directories: int

    average_directory_depth: float

    has_source_directory: bool

    has_test_directory: bool

    has_documentation_directory: bool

    has_configuration_directory: bool

    monorepo: bool

    layered_structure: bool

    package_manager_directories: list[str]

    root_directories: int


# --------------------------------------------------------
# Health
# --------------------------------------------------------

class HealthResponse(BaseModel):
    health_score: int
    documentation_files: int
    documentation_coverage: float
    todo_count: int
    large_files: int
    empty_files: int
    source_files: int
    documented_source_files: int
    config_files: int
    has_readme: bool
    has_license: bool
    has_ci: bool
    hidden_files: int


# --------------------------------------------------------
# Recent Files
# --------------------------------------------------------

class RecentFileResponse(BaseModel):
    path: str
    language: str
    last_modified: str
    size: int


class FileSummaryResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
    )

    count: int
    recent_files: list[RecentFileResponse] = []


# --------------------------------------------------------
# Dashboard
# --------------------------------------------------------

class RepositoryDashboardResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
    )

    repository: RepositoryInfoResponse

    summary: str | None = None

    statistics: StatisticsResponse

    languages: LanguagesResponse

    frameworks: dict[str, Any]

    architecture: ArchitectureResponse

    dependencies: dict[str, Any]

    health: HealthResponse

    files: FileSummaryResponse