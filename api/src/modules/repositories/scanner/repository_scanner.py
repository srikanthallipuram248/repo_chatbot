from __future__ import annotations

from pathlib import Path
from time import perf_counter
from typing import Iterator
from uuid import UUID

from src.core.logging import get_logger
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

logger = get_logger(__name__)


class RepositoryScanner:
    """
    Scans a repository and returns supported source files.

    Responsibilities
    ----------------
    - Validate repository path
    - Enumerate repository files
    - Filter unsupported files
    - Detect programming language
    - Calculate checksum
    - Build RepositoryFileModel objects

    This class intentionally contains no parser,
    AI or framework-specific logic.
    """

    def scan(
        self,
        repository_id: UUID | str,
        repository_path: str,
    ) -> list[RepositoryFileModel]:

        started = perf_counter()

        root = Path(repository_path).resolve()

        self._validate_repository(root)

        logger.info(
            "Scanning repository: %s",
            root,
        )

        repository_files: list[RepositoryFileModel] = []

        visited = 0
        supported = 0
        skipped = 0
        failed = 0

        for file_path in self._iter_files(root):

            visited += 1

            if not file_path.is_file():
                continue

            if FileFilter.should_skip(file_path):
                skipped += 1
                continue

            try:

                repository_files.append(
                    self._build_repository_file(
                        repository_id=str(repository_id),
                        repository_root=root,
                        file_path=file_path,
                    )
                )

                supported += 1

            except Exception:

                failed += 1

                logger.exception(
                    "Failed scanning file: %s",
                    file_path,
                )

        elapsed = perf_counter() - started

        logger.info(
            (
                "Repository scan completed | "
                "visited=%d "
                "supported=%d "
                "skipped=%d "
                "failed=%d "
                "duration=%.2fs"
            ),
            visited,
            supported,
            skipped,
            failed,
            elapsed,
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
        """
        Yield repository files in deterministic order.
        """

        yield from sorted(
            repository_root.rglob("*")
        )

    @staticmethod
    def _build_repository_file(
        repository_id: str,
        repository_root: Path,
        file_path: Path,
    ) -> RepositoryFileModel:

        stat = file_path.stat()

        return RepositoryFileModel(
            repository_id=repository_id,
            path=str(
                file_path.relative_to(
                    repository_root
                )
            ),
            extension=file_path.suffix.lower(),
            language=LanguageDetector.detect(
                file_path
            ),
            size=stat.st_size,
            checksum=ChecksumService.calculate(
                file_path
            ),
        )