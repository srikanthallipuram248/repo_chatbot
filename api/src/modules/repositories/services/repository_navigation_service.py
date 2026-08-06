from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session
from src.core.logging import get_logger
from src.modules.repositories.services.repository_file_service import (
    RepositoryFileService,
)
from src.modules.repositories.services.repository_tree_service import (
    RepositoryTreeService,
)

logger = get_logger(__name__)


class RepositoryNavigationService:
    """
    Repository Navigation Service.

    Responsibilities
    ----------------
    - Repository explorer
    - Open files
    - Folder navigation
    - Breadcrumb generation
    - File search
    - Generic for any Git provider
    """

    def __init__(
        self,
        db: Session,
    ) -> None:
        self.tree_service = RepositoryTreeService(
            db,
        )

        self.file_service = RepositoryFileService(
            db,
        )
        
    
    
    def get_navigation(
        self,
        repository_id: UUID,
    ) -> dict[str, Any]:
        """
        Return repository explorer tree.
        """

        logger.info(
            "Loading repository navigation | %s",
            repository_id,
        )

        return self.tree_service.build_tree(
            repository_id,
        )
        
    def open_file(
        self,
        repository_id: UUID,
        path: str,
    ) -> dict[str, Any]:
        """
        Open repository file.
        """

        logger.info(
            "Opening file %s",
            path,
        )

        return self.file_service.get_file(
            repository_id,
            path,
        )
    
    
    @staticmethod
    def build_breadcrumb(
        path: str,
    ) -> list[dict[str, Any]]:
        """
        Build breadcrumb navigation.
        """

        path = path.replace(
            "\\",
            "/",
        )

        parts = [
            part
            for part in path.split("/")
            if part
        ]

        breadcrumbs = []

        current = ""

        for part in parts:

            current = (
                f"{current}/{part}"
                if current
                else part
            )

            breadcrumbs.append(
                {
                    "name": part,
                    "path": current,
                }
            )

        return breadcrumbs

    
    def search_files(
        self,
        repository_id: UUID,
        query: str,
    ) -> list[dict[str, Any]]:
        """
        Search files and directories by name.
        """

        tree = self.get_navigation(
            repository_id,
        )

        results: list[dict[str, Any]] = []

        self._search_nodes(
            tree["tree"],
            query.strip().lower(),
            results,
        )

        results.sort(
            key=lambda item: (
                item["type"] != "directory",
                item["name"].lower(),
            ),
        )

        logger.info(
            "Repository search completed | query=%s results=%d",
            query,
            len(results),
        )

        return results


    def _search_nodes(
        self,
        nodes: list[dict[str, Any]],
        query: str,
        results: list[dict[str, Any]],
    ) -> None:
        """
        Search recursively.
        """

        for node in nodes:

            if (
                query
                in node["name"].lower()
            ):
                results.append(
                    {
                        "name": node["name"],
                        "path": node["path"],
                        "type": node["type"],
                    }
                )

            if (
                node["type"] == "directory"
            ):
                self._search_nodes(
                    node["children"],
                    query,
                    results,
                )
    
    
    def list_directory(
        self,
        repository_id: UUID,
        path: str,
    ) -> list[dict[str, Any]]:
        """
        Return children of a directory.
        """

        tree = self.get_navigation(
            repository_id,
        )

        node = self.find_node(
            tree["tree"],
            path,
        )

        if node is None:
            return []

        if node["type"] != "directory":
            return []

        children = sorted(
            node["children"],
            key=lambda item: (
                item["type"] != "directory",
                item["name"].lower(),
            ),
        )

        logger.info(
            "Repository directory opened | path=%s children=%d",
            path,
            len(children),
        )

        return children

    
    def find_node(
        self,
        nodes: list[dict[str, Any]],
        path: str,
    ) -> dict[str, Any] | None:
        """
        Find node by repository path.
        """

        for node in nodes:

            if node["path"] == path:
                return node

            if (
                node["type"] == "directory"
            ):
                found = self.find_node(
                    node["children"],
                    path,
                )

                if found is not None:
                    return found

        return None