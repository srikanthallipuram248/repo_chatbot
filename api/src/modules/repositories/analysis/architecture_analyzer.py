from __future__ import annotations

import time
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from src.core.logging import get_logger

logger = get_logger(__name__)


@dataclass(slots=True)
class ArchitectureAnalysis:
    """
    Repository architecture summary.
    """

    architecture: str

    total_directories: int

    top_level_directories: list[str]

    directory_depth: int

    largest_directories: dict[str, int]

    leaf_directories: int

    average_directory_depth: float

    has_source_directory: bool

    has_test_directory: bool

    has_documentation_directory: bool

    has_configuration_directory: bool

    monorepo: bool

    layered_structure: bool

    package_manager_directories: list[str]

    root_directories: int


class ArchitectureAnalyzer:
    """
    Analyze repository directory structure.

    This analyzer intentionally remains
    language-agnostic and framework-agnostic.
    """

    SOURCE_DIRS = {
        "src",
        "source",
        "app",
        "apps",
        "lib",
    }

    TEST_DIRS = {
        "test",
        "tests",
        "__tests__",
    }

    DOC_DIRS = {
        "docs",
        "documentation",
    }

    CONFIG_DIRS = {
        "config",
        "configs",
        ".github",
        ".gitlab",
    }

    PACKAGE_MANAGER_DIRS = {
        "node_modules",
        "vendor",
        ".venv",
        "venv",
        "__pycache__",
        ".gradle",
        "target",
        "build",
        "dist",
        "bin",
        "obj",
    }

    def analyze(
        self,
        repository_path: str,
    ) -> ArchitectureAnalysis:

        started = time.perf_counter()

        root = Path(repository_path)

        directories = [
            directory
            for directory in root.rglob("*")
            if directory.is_dir()
        ]

        top_level = sorted(
            child.name
            for child in root.iterdir()
            if child.is_dir()
        )

        largest = self._largest_directories(
            root,
            directories,
        )

        depth = self._max_depth(
            root,
            directories,
        )

        average_depth = self._average_depth(
            root,
            directories,
        )

        leaf_directories = self._leaf_directory_count(
            directories,
        )

        names = {
            name.lower()
            for name in top_level
        }

        package_manager_directories = sorted(
            names & self.PACKAGE_MANAGER_DIRS
        )

        monorepo = (
            {"apps", "packages"}.issubset(names)
            or {"services", "packages"}.issubset(names)
        )

        layered_structure = bool(
            names & self.SOURCE_DIRS
        ) and (
            bool(names & self.TEST_DIRS)
            or bool(names & self.CONFIG_DIRS)
        )

        analysis = ArchitectureAnalysis(
            architecture=self._detect_architecture(
                names,
            ),
            total_directories=len(directories),
            top_level_directories=top_level,
            directory_depth=depth,
            largest_directories=largest,
            leaf_directories=leaf_directories,
            average_directory_depth=average_depth,
            has_source_directory=bool(
                names & self.SOURCE_DIRS
            ),
            has_test_directory=bool(
                names & self.TEST_DIRS
            ),
            has_documentation_directory=bool(
                names & self.DOC_DIRS
            ),
            has_configuration_directory=bool(
                names & self.CONFIG_DIRS
            ),
            monorepo=monorepo,

            layered_structure=layered_structure,

            package_manager_directories=package_manager_directories,

            root_directories=len(top_level),
        )

        logger.info(
            (
                "Architecture analysis completed | "
                "directories=%d "
                "depth=%d "
                "architecture=%s "
                "time=%.2f ms"
            ),
            analysis.total_directories,
            analysis.directory_depth,
            analysis.architecture,
            (time.perf_counter() - started)
            * 1000,
        )

        return analysis

    @staticmethod
    def _largest_directories(
        root: Path,
        directories: list[Path],
    ) -> dict[str, int]:

        counter: Counter[str] = Counter()

        for directory in directories:

            relative = directory.relative_to(root)

            if relative.parts:
                counter[
                    relative.parts[0]
                ] += 1

        return dict(counter.most_common())

    @staticmethod
    def _max_depth(
        root: Path,
        directories: list[Path],
    ) -> int:

        if not directories:
            return 0

        return max(
            len(
                directory.relative_to(root).parts
            )
            for directory in directories
        )

    @staticmethod
    def _average_depth(
        root: Path,
        directories: list[Path],
    ) -> float:

        if not directories:
            return 0.0

        total = sum(
            len(
                directory.relative_to(root).parts
            )
            for directory in directories
        )

        return round(
            total / len(directories),
            2,
        )

    @staticmethod
    def _leaf_directory_count(
        directories: list[Path],
    ) -> int:

        count = 0

        directory_set = set(directories)

        for directory in directories:

            has_child = any(
                child.parent == directory
                for child in directory_set
            )

            if not has_child:
                count += 1

        return count

    @staticmethod
    def _detect_architecture(
        names: set[str],
    ) -> str:

        if {
            "frontend",
            "backend",
        }.issubset(names):
            return "Full Stack"

        if {
            "client",
            "server",
        }.issubset(names):
            return "Client-Server"

        if {
            "apps",
            "packages",
        }.issubset(names):
            return "Monorepo"

        if {
            "services",
            "gateway",
        }.issubset(names):
            return "Microservices"

        if "services" in names:
            return "Service-Oriented"

        if {
            "src",
            "config",
        }.issubset(names):
            return "Layered"

        if "src" in names:
            return "Source-Based"

        return "General Repository"