from __future__ import annotations

from collections import Counter
from pathlib import PurePosixPath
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

logger = get_logger(__name__)


class RepositoryArchitectureService:
    """
    Repository Architecture Service.

    Responsibilities
    ----------------
    - Analyze repository structure
    - Detect modules
    - Detect repository layers
    - Build architecture graph
    - Provider independent
    """

    def __init__(
        self,
        db: Session,
    ) -> None:

        self.file_repository = RepositoryFileRepository(
            db,
        )

    def analyze(
        self,
        repository_id: UUID,
    ) -> dict[str, Any]:
        """
        Analyze repository architecture.
        """

        logger.info(
            "Analyzing repository architecture | repository=%s",
            repository_id,
        )

        files = self.file_repository.get_by_repository_id(
            repository_id,
        )

        if not files:

            return {
                "modules": [],
                "directories": [],
                "dependencies": [],
                "statistics": {},
            }

        directories = self._extract_directories(
            files,
        )

        modules = self._detect_modules(
            directories,
        )

        dependencies = self._build_dependencies(
            modules,
        )

        statistics = self._build_statistics(
            files,
            directories,
        )

        logger.info(
            "Repository architecture analyzed | modules=%d directories=%d",
            len(modules),
            len(directories),
        )

        return {
            "modules": modules,
            "directories": directories,
            "dependencies": dependencies,
            "statistics": statistics,
        }

    def _extract_directories(
        self,
        files: list[RepositoryFileModel],
    ) -> list[dict[str, Any]]:
        """
        Extract unique directories.
        """

        directories: dict[str, dict[str, Any]] = {}

        for file in files:

            path = PurePosixPath(
                file.path.replace(
                    "\\",
                    "/",
                )
            )

            current = ""

            for part in path.parts[:-1]:

                current = (
                    f"{current}/{part}"
                    if current
                    else part
                )

                node = directories.setdefault(
                    current,
                    {
                        "name": part,
                        "path": current,
                        "files": 0,
                    },
                )

                node["files"] += 1

        return sorted(
            directories.values(),
            key=lambda item: item["path"],
        )

    def _detect_modules(
        self,
        directories: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        """
        Detect logical repository modules.
        """

        modules = []

        known_modules = {
            "src",
            "app",
            "api",
            "core",
            "config",
            "configs",
            "service",
            "services",
            "controller",
            "controllers",
            "repository",
            "repositories",
            "model",
            "models",
            "entity",
            "entities",
            "schema",
            "schemas",
            "middleware",
            "middlewares",
            "routes",
            "router",
            "utils",
            "common",
            "shared",
            "tests",
            "test",
            "docs",
            "documentation",
            "frontend",
            "backend",
        }

        for directory in directories:

            name = directory["name"].lower()

            if name in known_modules:

                modules.append(
                    {
                        "id": directory["path"],
                        "name": directory["name"],
                        "type": "module",
                        "path": directory["path"],
                        "files": directory["files"],
                    }
                )

            elif directory["files"] >= 2:

                modules.append(
                    {
                        "id": directory["path"],
                        "name": directory["name"],
                        "type": "directory",
                        "path": directory["path"],
                        "files": directory["files"],
                    }
                )

        return modules

    def _build_dependencies(
        self,
        modules: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        """
        Build repository architecture relationships.

        Relationships:
        Repository
            ├── Module
            └── Parent Module -> Child Module
        """

        dependencies: list[dict[str, Any]] = []

        module_paths = {
            module["path"]: module
            for module in modules
        }

        # Repository -> Module
        for module in modules:

            dependencies.append(
                {
                    "source": "repository",
                    "target": module["name"],
                    "type": "contains",
                }
            )

        # Parent -> Child
        for module in modules:

            path = PurePosixPath(module["path"])

            if len(path.parts) <= 1:
                continue

            parent_path = str(path.parent)

            if parent_path in module_paths:

                dependencies.append(
                    {
                        "source": module_paths[parent_path]["name"],
                        "target": module["name"],
                        "type": "contains",
                    }
                )

        return dependencies

    def _build_statistics(
        self,
        files: list[RepositoryFileModel],
        directories: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """
        Build architecture statistics.
        """

        extensions = Counter()
        languages = Counter()

        for file in files:

            if file.extension:
                extensions[file.extension] += 1

            if file.language:
                languages[file.language] += 1

        return {
            "total_files": len(files),
            "total_directories": len(directories),
            "languages": dict(languages),
            "extensions": dict(extensions),
        }