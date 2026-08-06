from __future__ import annotations

from uuid import UUID

from sqlalchemy.orm import Session
from typing import Any
from src.core.logging import get_logger
from src.modules.repositories.repositories.repository_file_repository import (
    RepositoryFileRepository,
)

from src.modules.repositories.models.repository_file_model import (
    RepositoryFileModel,
)

from src.modules.repositories.schemas.repository_tree_response import (
    RepositoryTreeResponse,
)

logger = get_logger(__name__)


class RepositoryTreeService:
    """
    Repository Tree Service.

    Responsibilities
    ----------------
    - Build repository directory tree
    - Organize files into nested folders
    - Return GitHub-style hierarchy
    - Support unlimited directory depth
    - Provider independent
    """

    def __init__(
        self,
        db: Session,
    ) -> None:
        self.file_repository = RepositoryFileRepository(
            db,
        )

    def build_tree(
        self,
        repository_id: UUID,
    ) -> RepositoryTreeResponse:
        """
        Build repository directory tree.

        Returns
        -------
        {
            "repository_id": UUID,
            "tree": [],
            "total_files": int,
            "total_directories": int,
        }
        """
        logger.info(
            "Building repository tree | repository=%s",
            repository_id,
        )

        files = self._load_files(
            repository_id,
        )

        logger.info(
            "Repository files loaded | count=%d",
            len(files),
        )

        if not files:

            logger.warning(
                "No files found for repository %s",
                repository_id,
            )

            return self._empty_result(
                repository_id,
            )

        root = self._build_root()

        for file in files:
            self._insert_path(
                root=root,
                file=file,
            )

        self._sort_tree(
            root["children"],
        )

        directory_count = self._count_directories(
            root["children"],
        )

        return RepositoryTreeResponse(
            repository_id=repository_id,
            tree=root["children"],
            total_files=len(files),
            total_directories=directory_count,
        )
    
    
    
    def _load_files(
        self,
        repository_id: UUID,
    ) -> list[RepositoryFileModel]:
        """
        Load all indexed repository files.
        """

        return self.file_repository.get_by_repository_id(
            repository_id,
        )

    

    @staticmethod
    def _empty_result(
        repository_id: UUID,
    ) -> dict[str, Any]:
        """
        Return an empty repository tree.
        """

        RepositoryTreeResponse(
            repository_id=repository_id,
            tree=[],
            total_files=0,
            total_directories=0,
        )
    
    
    @staticmethod
    def _build_root() -> dict[str, Any]:
        """
        Build root tree node.
        """

        return {
            "name": "root",
            "path": "",
            "type": "root",
            "children": [],
        }
    
    
    def _insert_path(
        self,
        *,
        root: dict[str, Any],
        file: RepositoryFileModel,
    ) -> None:
        """
        Insert a repository file into the directory tree.
        """

        normalized_path = (
            file.path
            .replace("\\", "/")
        )

        parts = [
            part
            for part in normalized_path.split("/")
            if part
        ]

        current = root

        for index, part in enumerate(parts):

            is_file = index == len(parts) - 1

            if is_file:

                current["children"].append(
                    self._build_file_node(
                        name=part,
                        path=normalized_path,
                        file=file,
                    )
                )

                return

            path = "/".join(
                parts[: index + 1]
            )

            directory = next(
                (
                    child
                    for child in current["children"]
                    if (
                        child["type"] == "directory"
                        and child["name"] == part
                    )
                ),
                None,
            )

            if directory is None:

                directory = self._build_directory_node(
                    name=part,
                    path=path,
                )

                current["children"].append(
                    directory,
                )

            current = directory
        
    
    
    @staticmethod
    def _build_directory_node(
        *,
        name: str,
        path: str,
    ) -> dict[str, Any]:
        """
        Create a directory node.
        """

        return {
            "name": name,
            "path": path,
            "type": "directory",
            "children": [],
        }

    @staticmethod
    def _build_file_node(
        *,
        name: str,
        path: str,
        file: RepositoryFileModel,
    ) -> dict[str, Any]:
        """
        Create a file node.
        """

        return {
            "name": name,
            "path": path,
            "type": "file",
            "language": file.language,
            "extension": file.extension,
            "size": file.size,
        }
    
    def _sort_tree(
        self,
        nodes: list[dict[str, Any]],
    ) -> None:
        """
        Sort tree recursively.

        Rules
        -----
        1. Directories first
        2. Files second
        3. Alphabetical order
        """

        nodes.sort(
            key=lambda node: (
                node["type"] != "directory",
                node["name"].lower(),
            )
        )

        for node in nodes:

            if node["type"] == "directory":

                self._sort_tree(
                    node["children"],
                )
    
    
    def _count_directories(
        self,
        nodes: list[dict[str, Any]],
    ) -> int:
        """
        Count directories recursively.
        """

        total = 0

        for node in nodes:

            if node["type"] != "directory":
                continue

            total += 1

            total += self._count_directories(
                node["children"],
            )

        return total