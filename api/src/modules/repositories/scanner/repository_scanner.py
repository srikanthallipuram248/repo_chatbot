from __future__ import annotations

import logging
from pathlib import Path
from time import perf_counter
from typing import Iterator

from src.modules.repositories.models.repository_file_model import (
    RepositoryFileModel,
)
from src.modules.repositories.scanner.checksum_service import (
    ChecksumService,
)
from src.modules.repositories.scanner.file_filter import (
    FileFilter,
)
from src.modules.repositories.scanner.language_detector import (
    LanguageDetector,
)

logger = logging.getLogger(__name__)


class RepositoryScanner:
    """
    Scans a repository and returns supported source files.

    Responsibilities:
    - Validate repository path
    - Enumerate repository files
    - Filter unsupported files
    - Detect programming language
    - Calculate checksum
    - Build RepositoryFileModel objects

    This class must remain generic and independent of any language,
    framework, parser, or AI logic.
    """

    def scan(
        self,
        repository_id: str,
        repository_path: str,
    ) -> list[RepositoryFileModel]:

        root = Path(repository_path).resolve()

        self._validate_repository(root)

        logger.info("Scanning repository: %s", root)

        start_time = perf_counter()

        repository_files: list[RepositoryFileModel] = []

        visited_files = 0
        skipped_files = 0
        failed_files = 0

        for path in self._iter_files(root):

            visited_files += 1

            if FileFilter.should_skip(path):
                skipped_files += 1
                continue

            try:

                repository_files.append(
                    self._build_repository_file(
                        repository_id=repository_id,
                        repository_root=root,
                        file_path=path,
                    )
                )

            except Exception:

                failed_files += 1

                logger.exception(
                    "Failed to scan file: %s",
                    path,
                )

        duration = perf_counter() - start_time

        logger.info(
            (
                "Repository scan completed | "
                "Visited=%d | Supported=%d | "
                "Skipped=%d | Failed=%d | "
                "Duration=%.2fs"
            ),
            visited_files,
            len(repository_files),
            skipped_files,
            failed_files,
            duration,
        )

        return repository_files

    @staticmethod
    def _validate_repository(
        repository_root: Path,
    ) -> None:

        if not repository_root.exists():
            raise FileNotFoundError(
                f"Repository does not exist: {repository_root}"
            )

        if not repository_root.is_dir():
            raise NotADirectoryError(
                f"Invalid repository path: {repository_root}"
            )

    @staticmethod
    def _iter_files(
        repository_root: Path,
    ) -> Iterator[Path]:

        yield from sorted(repository_root.rglob("*"))

    @staticmethod
    def _build_repository_file(
        repository_id: str,
        repository_root: Path,
        file_path: Path,
    ) -> RepositoryFileModel:

        stat = file_path.stat()

        return RepositoryFileModel(
            repository_id=repository_id,
            path=str(file_path.relative_to(repository_root)),
            extension=file_path.suffix.lower(),
            language=LanguageDetector.detect(file_path),
            size=stat.st_size,
            checksum=ChecksumService.calculate(file_path),
        )