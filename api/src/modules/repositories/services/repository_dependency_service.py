from __future__ import annotations

import re
from pathlib import Path
from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session

from src.core.logging import get_logger
from src.modules.repositories.models.repository_file_model import (
    RepositoryFileModel,
)
from src.modules.repositories.repositories.repository_file_repository import (
    RepositoryFileRepository,
)
from src.modules.repositories.repositories.repository_repository import (
    RepositoryRepository,
)

from src.modules.repositories.schemas.repository_dependency_response import (
    RepositoryDependencyGraphResponse,
    DependencyNode,
    DependencyEdge,
    DependencyStatistics,
)



logger = get_logger(__name__)


class RepositoryDependencyService:
    """
    Repository Dependency Service.

    Responsibilities
    ----------------
    - Detect internal dependencies
    - Detect external libraries
    - Build dependency graph
    - Generic for every language
    """

    def __init__(
        self,
        db: Session,
    ) -> None:

        self.repository_repository = (
            RepositoryRepository(db)
        )

        self.file_repository = (
            RepositoryFileRepository(db)
        )

    
    def analyze(
        self,
        repository_id: UUID,
    ) -> RepositoryDependencyGraphResponse:
        """
        Analyze repository dependencies.
        """

        logger.info(
            "Analyzing repository dependencies | repository=%s",
            repository_id,
        )

        repository = (
            self.repository_repository.get_by_id(
                repository_id,
            )
        )

        if repository is None:
            raise ValueError(
                "Repository not found.",
            )

        if not repository.local_path:
            raise ValueError(
                "Repository has not been cloned.",
            )

        files = (
            self.file_repository.get_by_repository_id(
                repository_id,
            )
        )

        nodes: list[dict[str, Any]] = []

        edges: list[dict[str, Any]] = []

        for file in files:

            nodes.append(
                DependencyNode(
                    id=file.path.replace("\\", "/"),
                    name=Path(file.path).name,
                    type="file",
                )
            )

            edges.extend(
                self._extract_dependencies(
                    repository_root=repository.local_path,
                    file=file,
                )
            )

        logger.info(
            "Repository dependency analysis completed | nodes=%d edges=%d",
            len(nodes),
            len(edges),
        )

        return RepositoryDependencyGraphResponse(
            repository_id=repository_id,
            nodes=nodes,
            edges=edges,
            statistics=DependencyStatistics(
                nodes=len(nodes),
                edges=len(edges),
            ),
        )
    
    def _extract_dependencies(
        self,
        *,
        repository_root: str,
        file: RepositoryFileModel,
    ) -> list[dict[str, Any]]:
        """
        Extract dependencies from a repository file.
        """

        file_path = (
            Path(repository_root)
            / file.path
        ).resolve()

        if not file_path.exists():

            logger.warning(
                "Repository file not found: %s",
                file.path,
            )

            return []

        try:

            text = file_path.read_text(
                encoding="utf-8",
                errors="ignore",
            )

        except Exception:

            logger.exception(
                "Unable to read repository file: %s",
                file.path,
            )

            return []

        extension = (
            file_path.suffix.lower()
        )

        edges: list[dict[str, Any]] = []

        for line_number, line in enumerate(
            text.splitlines(),
            start=1,
        ):

            dependency = self._parse_import(
                extension=extension,
                line=line,
            )

            if dependency is None:
                continue

            edges.append(
                DependencyEdge(
                    source=file.path.replace("\\", "/"),
                    target=dependency,
                    type="import",
                    line=line_number,
                )
            )

        return edges


    def _parse_import(
        self,
        *,
        extension: str,
        line: str,
    ) -> str | None:
        """
        Dispatch import parser
        based on file extension.
        """

        if extension == ".py":
            return self._parse_python_import(
                line,
            )

        if extension == ".php":
            return self._parse_php_import(line)

        if extension in {
            ".ts",
            ".tsx",
            ".js",
            ".jsx",
        }:
            return self._parse_typescript_import(
                line,
            )

        if extension == ".java":
            return self._parse_java_import(
                line,
            )

        if extension == ".go":
            return self._parse_go_import(
                line,
            )

        return self._parse_generic_import(
            line,
        )

    def _parse_php_import(
        self,
        line: str,
    ) -> str | None:

        line = line.strip()

        match = re.match(
            r"^use\s+([A-Za-z0-9_\\\\]+)",
            line,
        )

        if match:
            return match.group(1)

        return None
    
    
    def _parse_python_import(
        self,
        line: str,
    ) -> str | None:
        """
        Parse Python imports.
        """

        line = line.strip()

        if not line:
            return None

        import_match = re.match(
            r"^import\s+([A-Za-z0-9_.,\s]+)",
            line,
        )

        if import_match:

            modules = (
                import_match.group(1)
                .split(",")
            )

            return (
                modules[0]
                .strip()
            )

        from_match = re.match(
            r"^from\s+([A-Za-z0-9_.]+)\s+import\s+",
            line,
        )

        if from_match:

            return from_match.group(
                1,
            )

        return None


    def _parse_typescript_import(
        self,
        line: str,
    ) -> str | None:
        """
        Parse TypeScript / JavaScript imports.
        """

        line = line.strip()

        if not line:
            return None

        match = re.search(
            r'from\s+["\']([^"\']+)["\']',
            line,
        )

        if match:

            return match.group(
                1,
            )

        match = re.search(
            r'require\(["\']([^"\']+)["\']\)',
            line,
        )

        if match:

            return match.group(
                1,
            )

        match = re.search(
            r'import\(["\']([^"\']+)["\']\)',
            line,
        )

        if match:

            return match.group(
                1,
            )

        return None


    def _parse_java_import(
        self,
        line: str,
    ) -> str | None:
        """
        Java import parser.
        """

        match = re.match(
            r"^import\s+([A-Za-z0-9_.]+);",
            line.strip(),
        )

        return match.group(1) if match else None


    def _parse_go_import(
        self,
        line: str,
    ) -> str | None:
        """
        Go import parser.
        """

        match = re.search(
            r'"([^"]+)"',
            line,
        )

        return match.group(1) if match else None


    def _parse_generic_import(
        self,
        line: str,
    ) -> str | None:
        """
        Generic parser for unsupported languages.
        """

        return None


    @staticmethod
    def _build_statistics(
        nodes: list[dict[str, Any]],
        edges: list[dict[str, Any]],
    ) -> dict[str, int]:
        """
        Build dependency graph statistics.
        """

        return {
            "nodes": len(nodes),
            "edges": len(edges),
        }