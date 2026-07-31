from __future__ import annotations

import re

from src.modules.repositories.enums.repository_source import (
    RepositorySource,
)


class SourceDetector:
    """
    Detect the source type of a repository.
    """

    _PATTERNS: tuple[tuple[RepositorySource, re.Pattern[str]], ...] = (
        (
            RepositorySource.GITHUB,
            re.compile(
                r"^(https://github\.com/|git@github\.com:).+/.+(\.git)?$",
                re.IGNORECASE,
            ),
        ),
        (
            RepositorySource.GITLAB,
            re.compile(
                r"^(https://gitlab\.com/|git@gitlab\.com:).+/.+(\.git)?$",
                re.IGNORECASE,
            ),
        ),
        (
            RepositorySource.BITBUCKET,
            re.compile(
                r"^(https://bitbucket\.org/|git@bitbucket\.org:).+/.+(\.git)?$",
                re.IGNORECASE,
            ),
        ),
        (
            RepositorySource.AZURE_DEVOPS,
            re.compile(
                r"^(https://dev\.azure\.com/|git@ssh\.dev\.azure\.com:).+",
                re.IGNORECASE,
            ),
        ),
    )

    @classmethod
    def detect(
        cls,
        source: str,
    ) -> RepositorySource:
        """
        Detect repository source type.
        """

        source = source.strip()

        for source_type, pattern in cls._PATTERNS:

            if pattern.match(source):
                return source_type

        if cls._is_zip(source):
            return RepositorySource.ZIP

        return RepositorySource.LOCAL

    @staticmethod
    def _is_zip(
        source: str,
    ) -> bool:
        """
        Return True if the source is a ZIP archive.
        """

        return source.lower().endswith(".zip")