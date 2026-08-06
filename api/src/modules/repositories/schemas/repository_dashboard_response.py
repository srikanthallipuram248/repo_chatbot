from __future__ import annotations

from typing import Any
from uuid import UUID

from pydantic import BaseModel
from pydantic import ConfigDict
from pydantic import Field

from src.modules.repositories.enums.repository_status import (
    RepositoryStatus,
)


# --------------------------------------------------------
# Repository
# --------------------------------------------------------

class RepositoryInfoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    branch: str | None = None
    status: RepositoryStatus
    source: str
    url: str |None = None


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

    languages: list[LanguageItemResponse] = Field(
        default_factory=list
    )


# --------------------------------------------------------
# Architecture
# --------------------------------------------------------

class ArchitectureResponse(BaseModel):

    architecture: str = "Unknown"

    total_directories: int = 0

    top_level_directories: list[str] = Field(
        default_factory=list
    )

    directory_depth: int = 0

    largest_directories: dict[str, int] = Field(
        default_factory=dict
    )

    leaf_directories: int = 0

    average_directory_depth: float = 0

    has_source_directory: bool = False

    has_test_directory: bool = False

    has_documentation_directory: bool = False

    has_configuration_directory: bool = False

    monorepo: bool = False

    layered_structure: bool = False

    package_manager_directories: list[str] = Field(
        default_factory=list
    )

    root_directories: int = 0


# --------------------------------------------------------
# Health
# --------------------------------------------------------

class HealthResponse(BaseModel):

    health_score: int = 0

    documentation_files: int = 0

    documentation_coverage: float = 0

    todo_count: int = 0

    large_files: int = 0

    empty_files: int = 0

    source_files: int = 0

    documented_source_files: int = 0

    config_files: int = 0

    has_readme: bool = False

    has_license: bool = False

    has_ci: bool = False

    hidden_files: int = 0

    # -----------------------------
    # Missing fields used by service
    # -----------------------------

    binary_files: int = 0

    average_file_size: float = 0

    largest_file_size: int = 0

    has_gitignore: bool = False

    has_docker: bool = False

    has_editorconfig: bool = False


# --------------------------------------------------------
# Recent Files
# --------------------------------------------------------

class RecentFileResponse(BaseModel):

    path: str

    language: str

    last_modified: str

    size: int


class FileSummaryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    count: int = 0

    recent_files: list[RecentFileResponse] = Field(
        default_factory=list
    )


# --------------------------------------------------------
# Dashboard
# --------------------------------------------------------

class RepositoryDashboardResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    repository: RepositoryInfoResponse

    summary: str | None = None

    statistics: StatisticsResponse

    languages: LanguagesResponse

    frameworks: dict[str, Any] = Field(
        default_factory=dict
    )

    architecture: ArchitectureResponse

    dependencies: dict[str, Any] = Field(
        default_factory=dict
    )

    health: HealthResponse

    files: FileSummaryResponse