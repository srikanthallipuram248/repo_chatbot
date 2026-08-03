from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path

from src.core.logging import get_logger
from src.modules.repositories.models.repository_file_model import (
    RepositoryFileModel,
)
from src.modules.repositories.parser.models.parsed_module import (
    ParsedModule,
)

logger = get_logger(__name__)


@dataclass(slots=True)
class HealthAnalysis:
    """
    Repository health summary.
    """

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

    binary_files: int

    average_file_size: float

    largest_file_size: int

    has_gitignore: bool

    has_docker: bool

    has_editorconfig: bool


class HealthAnalyzer:
    """
    Analyze repository health metrics.

    Performs deterministic repository health analysis.
    """

    TODO_KEYWORDS = (
        "TODO",
        "FIXME",
        "HACK",
        "XXX",
    )

    DOCUMENTATION_EXTENSIONS = {
        ".md",
        ".rst",
    }

    SOURCE_EXTENSIONS = {
        ".py",
        ".js",
        ".jsx",
        ".ts",
        ".tsx",
        ".java",
        ".go",
        ".cs",
        ".rs",
        ".php",
        ".rb",
        ".kt",
    }

    CONFIG_EXTENSIONS = {
        ".json",
        ".yaml",
        ".yml",
        ".toml",
        ".ini",
        ".cfg",
        ".xml",
        ".properties",
    }

    LARGE_FILE_LINES = 500

    def analyze(
        self,
        repository_path: str,
        scanned_files: list[RepositoryFileModel],
        parsed_modules: list[ParsedModule],
    ) -> HealthAnalysis:

        started = time.perf_counter()

        root = Path(repository_path)

        todo_count = 0
        documentation_files = 0
        empty_files = 0
        large_files = 0

        source_files = 0
        documented_source_files = 0

        config_files = 0
        hidden_files = 0

        binary_files = 0

        total_size = 0

        largest_file_size = 0

        has_gitignore = False

        has_docker = False

        has_editorconfig = False

        has_readme = False
        has_license = False
        has_ci = False

        documented_modules = {
            module.file_path
            for module in parsed_modules
            if module.docstring
        }

        for repository_file in scanned_files:

            file_path = root / repository_file.path

            file_name = file_path.name.lower()

            if file_name == ".gitignore":
                has_gitignore = True

            if file_name == ".editorconfig":
                has_editorconfig = True

            if file_name == "dockerfile":
                has_docker = True

            suffix = file_path.suffix.lower()

            if suffix in self.DOCUMENTATION_EXTENSIONS:
                documentation_files += 1

            if suffix in self.CONFIG_EXTENSIONS:
                config_files += 1

            if suffix in self.SOURCE_EXTENSIONS:

                source_files += 1

                if repository_file.path in documented_modules:
                    documented_source_files += 1

            if file_name.startswith("."):
                hidden_files += 1

            if file_name.startswith("readme"):
                has_readme = True

            if file_name.startswith("license"):
                has_license = True

            if (
                ".github/workflows"
                in repository_file.path.replace("\\", "/").lower()
            ):
                has_ci = True

            if not file_path.exists():
                continue

            try:
                size = file_path.stat().st_size

                total_size += size

                if size > largest_file_size:
                    largest_file_size = size

            except OSError:
                continue

            try:
                with file_path.open("rb") as file:
                    if b"\x00" in file.read(1024):
                        binary_files += 1
            except OSError:
                pass

            try:

                content = file_path.read_text(
                    encoding="utf-8",
                    errors="ignore",
                )

            except OSError:
                continue

            if not content.strip():
                empty_files += 1

            line_count = len(
                content.splitlines()
            )

            if line_count > self.LARGE_FILE_LINES:
                large_files += 1

            upper = content.upper()

            for keyword in self.TODO_KEYWORDS:
                todo_count += upper.count(keyword)

        documentation_coverage = (
            round(
                documented_source_files
                / source_files
                * 100,
                2,
            )
            if source_files
            else 0.0
        )

        average_file_size = (
            round(total_size / len(scanned_files), 2)
            if scanned_files
            else 0.0
        )

        health_score = self._calculate_health_score(
            todo_count=todo_count,
            empty_files=empty_files,
            large_files=large_files,
            documentation_coverage=documentation_coverage,
        )

        logger.info(
            (
                "Health analysis completed | "
                "score=%d "
                "todos=%d "
                "coverage=%.2f%% "
                "time=%.2f ms"
            ),
            health_score,
            todo_count,
            documentation_coverage,
            (time.perf_counter() - started) * 1000,
        )

        return HealthAnalysis(
            health_score=health_score,
            documentation_files=documentation_files,
            documentation_coverage=documentation_coverage,

            todo_count=todo_count,
            large_files=large_files,
            empty_files=empty_files,

            source_files=source_files,
            documented_source_files=documented_source_files,

            config_files=config_files,

            has_readme=has_readme,
            has_license=has_license,
            has_ci=has_ci,

            hidden_files=hidden_files,

            binary_files=binary_files,

            average_file_size=average_file_size,

            largest_file_size=largest_file_size,

            has_gitignore=has_gitignore,

            has_docker=has_docker,

            has_editorconfig=has_editorconfig,
        )

    @staticmethod
    def _calculate_health_score(
        *,
        todo_count: int,
        empty_files: int,
        large_files: int,
        documentation_coverage: float,
    ) -> int:

        score = 100

        score -= min(todo_count, 20)
        score -= min(empty_files * 2, 10)
        score -= min(large_files * 3, 15)

        if documentation_coverage < 25:
            score -= 20
        elif documentation_coverage < 50:
            score -= 10

        return max(0, min(score, 100))