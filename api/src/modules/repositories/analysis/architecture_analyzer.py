from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from pathlib import Path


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


class ArchitectureAnalyzer:
    """
    Analyze the overall repository structure.

    This analyzer intentionally avoids framework- or
    language-specific assumptions.
    """

    def analyze(
        self,
        repository_path: str,
    ) -> ArchitectureAnalysis:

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

        return ArchitectureAnalysis(
            architecture=self._detect_architecture(
                top_level,
            ),
            total_directories=len(directories),
            top_level_directories=top_level,
            directory_depth=self._max_depth(
                root,
                directories,
            ),
            largest_directories=largest,
        )

    @staticmethod
    def _largest_directories(
        root: Path,
        directories: list[Path],
    ) -> dict[str, int]:

        counter: Counter[str] = Counter()

        for directory in directories:

            relative = directory.relative_to(root)

            if relative.parts:
                counter[relative.parts[0]] += 1

        return dict(counter.most_common())

    @staticmethod
    def _max_depth(
        root: Path,
        directories: list[Path],
    ) -> int:

        if not directories:
            return 0

        return max(
            len(directory.relative_to(root).parts)
            for directory in directories
        )

    @staticmethod
    def _detect_architecture(
        top_level_directories: list[str],
    ) -> str:

        names = {
            name.lower()
            for name in top_level_directories
        }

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

        if "services" in names:
            return "Service-Oriented"

        return "General Repository"