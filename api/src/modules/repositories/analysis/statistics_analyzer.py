from __future__ import annotations

import time
from collections import Counter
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
class StatisticsAnalysis:
    """
    Repository statistics summary.
    """

    files: int
    directories: int
    lines_of_code: int

    classes: int
    functions: int
    apis: int

    test_files: int

    source_files: int
    config_files: int
    documentation_files: int
    empty_files: int

    total_size_bytes: int
    average_file_size_bytes: float
    average_lines_per_file: float

    largest_file: str | None
    largest_file_size_bytes: int

    primary_language: str | None
    languages: dict[str, int]


class StatisticsAnalyzer:
    """
    Calculates deterministic repository statistics.
    """

    UNKNOWN_LANGUAGE = "Unknown"

    TEST_FILE_NAMES = (
        "test_",
        "_test.py",
        ".spec.",
        ".test.",
    )

    DOCUMENTATION_EXTENSIONS = {
        ".md",
        ".rst",
    }

    CONFIG_EXTENSIONS = {
        ".json",
        ".yaml",
        ".yml",
        ".toml",
        ".ini",
        ".cfg",
        ".properties",
        ".xml",
    }

    SOURCE_EXTENSIONS = {
        ".py",
        ".js",
        ".jsx",
        ".ts",
        ".tsx",
        ".java",
        ".kt",
        ".go",
        ".cs",
        ".php",
        ".rb",
        ".rs",
        ".cpp",
        ".c",
        ".h",
    }

    def analyze(
        self,
        repository_path: str,
        scanned_files: list[RepositoryFileModel],
        parsed_modules: list[ParsedModule],
    ) -> StatisticsAnalysis:

        started = time.perf_counter()

        root = Path(repository_path)

        directories: set[Path] = set()

        total_lines = 0
        total_size = 0

        largest_file = None
        largest_size = 0

        test_files = 0
        source_files = 0
        config_files = 0
        documentation_files = 0
        empty_files = 0

        language_counter: Counter[str] = Counter()

        for file in scanned_files:

            file_path = root / file.path

            directories.add(file_path.parent)

            language_counter[
                file.language or self.UNKNOWN_LANGUAGE
            ] += 1

            suffix = file_path.suffix.lower()

            if suffix in self.SOURCE_EXTENSIONS:
                source_files += 1

            if suffix in self.CONFIG_EXTENSIONS:
                config_files += 1

            if suffix in self.DOCUMENTATION_EXTENSIONS:
                documentation_files += 1

            if any(
                token in file_path.name.lower()
                for token in self.TEST_FILE_NAMES
            ):
                test_files += 1

            if not file_path.exists():
                continue

            try:

                stat = file_path.stat()

                total_size += stat.st_size

                if stat.st_size == 0:
                    empty_files += 1

                if stat.st_size > largest_size:
                    largest_size = stat.st_size
                    largest_file = file.path

                with file_path.open(
                    "r",
                    encoding="utf-8",
                    errors="ignore",
                ) as source:

                    line_count = sum(
                        1 for _ in source
                    )

                    total_lines += line_count

            except OSError:
                continue


        classes = sum(
            len(module.classes)
            for module in parsed_modules
        )

        functions = sum(
            len(module.functions)
            for module in parsed_modules
        )

        apis = sum(
            len(module.apis)
            for module in parsed_modules
        )

        average_size = (
            round(
                total_size / len(scanned_files),
                2,
            )
            if scanned_files
            else 0.0
        )

        average_lines = (
            round(
                total_lines / len(scanned_files),
                2,
            )
            if scanned_files
            else 0.0
        )

        known_languages = {
            k: v
            for k, v in language_counter.items()
            if k != self.UNKNOWN_LANGUAGE
        }

        primary_language = (
            max(
                known_languages,
                key=known_languages.get,
            )
            if known_languages
            else None
        )

        logger.info(
            (
                "Repository statistics completed | "
                "files=%d "
                "directories=%d "
                "lines=%d "
                "classes=%d "
                "functions=%d "
                "apis=%d "
                "time=%.2f ms"
            ),
            len(scanned_files),
            len(directories),
            total_lines,
            classes,
            functions,
            apis,
            (time.perf_counter() - started) * 1000,
        )
        
        print("\n========== STATISTICS RESULT ==========")
        print("Files:", len(scanned_files))
        print("Directories:", len(directories))
        print("Lines:", total_lines)
        print("Classes:", classes)
        print("Functions:", functions)
        print("Apis:", apis)
        print("======================================")

        return StatisticsAnalysis(
            files=len(scanned_files),
            directories=len(directories),
            lines_of_code=total_lines,
            classes=classes,
            functions=functions,
            apis=apis,
            test_files=test_files,
            source_files=source_files,
            config_files=config_files,
            documentation_files=documentation_files,
            empty_files=empty_files,
            total_size_bytes=total_size,
            average_file_size_bytes=average_size,
            average_lines_per_file=average_lines,
            largest_file=largest_file,
            largest_file_size_bytes=largest_size,
            primary_language=primary_language,
            languages=dict(language_counter),
        )