from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from src.modules.repositories.models.repository_file_model import RepositoryFileModel
from src.modules.repositories.parser.models.parsed_module import ParsedModule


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
    total_size_bytes: int
    average_file_size_bytes: float
    largest_file: str | None
    largest_file_size_bytes: int
    languages: dict[str, int]


class StatisticsAnalyzer:
    """
    Calculates repository statistics.

    This analyzer performs deterministic repository metrics
    without AI inference.
    """

    TEST_FILE_NAMES = (
        "test_",
        "_test.py",
        ".spec.",
        ".test.",
    )

    def analyze(
        self,
        repository_path: str,
        scanned_files: list[RepositoryFileModel],
        parsed_modules: list[ParsedModule],
    ) -> StatisticsAnalysis:

        root = Path(repository_path)

        directories: set[Path] = set()

        total_lines = 0
        total_size = 0

        largest_file: str | None = None
        largest_size = 0

        test_files = 0

        language_counter: Counter[str] = Counter()

        for file in scanned_files:

            file_path = root / file.path

            directories.add(file_path.parent)

            language_counter[file.language or "Unknown"] += 1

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

                if stat.st_size > largest_size:
                    largest_size = stat.st_size
                    largest_file = file.path

                with file_path.open(
                    "r",
                    encoding="utf-8",
                    errors="ignore",
                ) as source:

                    total_lines += sum(
                        1
                        for _ in source
                    )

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

        return StatisticsAnalysis(
            files=len(scanned_files),
            directories=len(directories),
            lines_of_code=total_lines,
            classes=classes,
            functions=functions,
            apis=apis,
            test_files=test_files,
            total_size_bytes=total_size,
            average_file_size_bytes=average_size,
            largest_file=largest_file,
            largest_file_size_bytes=largest_size,
            languages=dict(language_counter),
        )