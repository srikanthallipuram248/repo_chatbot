from __future__ import annotations

from pathlib import Path
from typing import Any
from uuid import UUID
from sqlalchemy.orm import Session

from src.core.logging import get_logger
from src.modules.repositories.repositories.repository_repository import (
    RepositoryRepository,
)

from src.modules.repositories.schemas.repository_file_response import (
    RepositoryFileResponse,
)

logger = get_logger(__name__)


class RepositoryFileService:
    """
    Repository File Service.

    Responsibilities
    ----------------
    - Read repository files
    - Validate repository
    - Prevent path traversal
    - Detect language
    - Detect binary files
    - Support multiple encodings
    - Return file metadata
    - Generic for any Git provider
    """

    MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB

    def __init__(
        self,
        db: Session,
    ) -> None:
        self.repository_repository = RepositoryRepository(
            db,
        )

    def get_file(
        self,
        repository_id: UUID,
        path: str,
    ) -> RepositoryFileResponse:

        """
        Return repository file content.
        """

        repository = self.repository_repository.get_by_id(
            repository_id,
        )

        if repository is None:
            raise ValueError(
                "Repository not found.",
            )

        if not repository.local_path:
            raise ValueError(
                "Repository has not been cloned.",
            )

        normalized_path = path.replace(
            "\\",
            "/",
        )

        file_path = self._resolve_file_path(
            repository.local_path,
            normalized_path,
        )

        self._validate_file(
            file_path,
        )

        logger.info(
            "Opening repository file | repository=%s path=%s",
            repository_id,
            normalized_path,
        )

        content, _ = self._read_file(
            file_path,
        )

        logger.info(
            "Repository file loaded | size=%d",
            file_path.stat().st_size,
        )

        return RepositoryFileResponse(
            repository_id=repository_id,
            path=normalized_path,
            language=self._detect_language(
                file_path,
            ),
            extension=file_path.suffix,
            content=content,
        )
    
    def _resolve_file_path(
        self,
        repository_root: str,
        relative_path: str,
    ) -> Path:
        """
        Resolve repository file path safely.
        """

        root = Path(
            repository_root,
        ).resolve()

        file_path = (
            root / relative_path
        ).resolve()

        if (
            root not in file_path.parents
            and file_path != root
        ):
            raise ValueError(
                "Invalid file path.",
            )

        if not file_path.exists():
            raise FileNotFoundError(
                relative_path,
            )

        if not file_path.is_file():
            raise ValueError(
                "Path is not a file.",
            )

        return file_path

    def _validate_file(
        self,
        file_path: Path,
    ) -> None:
        """
        Validate repository file.
        """

        size = file_path.stat().st_size

        if size > self.MAX_FILE_SIZE:
            raise ValueError(
                "File exceeds maximum supported size.",
            )

        with file_path.open(
            "rb",
        ) as stream:

            chunk = stream.read(
                1024,
            )

            if b"\x00" in chunk:
                raise ValueError(
                    "Binary files are not supported.",
                )

    @staticmethod
    def _read_file(
        file_path: Path,
    ) -> tuple[str, str]:
        """
        Read repository file using supported encodings.
        """

        encodings = (
            "utf-8",
            "utf-8-sig",
            "latin-1",
        )

        for encoding in encodings:

            try:

                return (
                    file_path.read_text(
                        encoding=encoding,
                    ),
                    encoding,
                )

            except UnicodeDecodeError:
                continue

        raise ValueError(
            "Unsupported file encoding.",
        )

    @staticmethod
    def _detect_language(
        file_path: Path,
    ) -> str:
        """
        Detect programming language from file extension.
        """

        mapping = {
            ".py": "Python",
            ".ts": "TypeScript",
            ".tsx": "React",
            ".js": "JavaScript",
            ".jsx": "React",
            ".java": "Java",
            ".go": "Go",
            ".cs": "C#",
            ".cpp": "C++",
            ".c": "C",
            ".json": "JSON",
            ".yaml": "YAML",
            ".yml": "YAML",
            ".xml": "XML",
            ".html": "HTML",
            ".css": "CSS",
            ".scss": "SCSS",
            ".md": "Markdown",
            ".sql": "SQL",
            ".sh": "Shell",
            ".php": "PHP",
            ".dockerfile": "Docker",
        }

        extension = file_path.suffix.lower()

        return mapping.get(
            extension,
            "Text",
        )