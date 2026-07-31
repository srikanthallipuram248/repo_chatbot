from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from src.modules.repositories.models.repository_file_model import RepositoryFileModel
from src.modules.repositories.parser.models.parsed_module import (
    ParsedModule,
)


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


class HealthAnalyzer:
    """
    Analyze repository health metrics.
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

    LARGE_FILE_LINES = 500

    def analyze(
        self,
        repository_path: str,
        scanned_files: list[RepositoryFileModel],
        parsed_modules: list[ParsedModule],
    ) -> HealthAnalysis:

        root = Path(repository_path)

        todo_count = 0
        documentation_files = 0
        empty_files = 0
        large_files = 0

        source_files = 0
        documented_source_files = 0

        documented_modules = {
            module.file_path
            for module in parsed_modules
            if module.docstring
        }

        for repository_file in scanned_files:

            file_path = root / repository_file.path

            if file_path.suffix.lower() in self.DOCUMENTATION_EXTENSIONS:
                documentation_files += 1

            if file_path.suffix.lower() in self.SOURCE_EXTENSIONS:
                source_files += 1

                if repository_file.path in documented_modules:
                    documented_source_files += 1

            if not file_path.exists():
                continue

            try:
                content = file_path.read_text(
                    encoding="utf-8",
                    errors="ignore",
                )
            except OSError:
                continue

            if not content.strip():
                empty_files += 1

            line_count = len(content.splitlines())

            if line_count > self.LARGE_FILE_LINES:
                large_files += 1

            for keyword in self.TODO_KEYWORDS:
                todo_count += content.count(keyword)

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

        health_score = self._calculate_health_score(
            todo_count=todo_count,
            empty_files=empty_files,
            large_files=large_files,
            documentation_coverage=documentation_coverage,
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