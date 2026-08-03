from __future__ import annotations

import time
from collections import Counter
from dataclasses import dataclass

from src.core.logging import get_logger
from src.modules.repositories.models.repository_file_model import (
    RepositoryFileModel,
)

logger = get_logger(__name__)


@dataclass(slots=True)
class LanguageStat:
    """
    Statistics for a programming language.
    """

    language: str
    files: int
    percentage: float


@dataclass(slots=True)
class LanguageAnalysis:
    """
    Repository language summary.
    """

    total_languages: int
    primary_language: str | None
    secondary_language: str | None
    has_multiple_languages: bool
    known_languages: int
    unknown_files: int
    languages: list[LanguageStat]


class LanguageAnalyzer:
    """
    Analyze source languages used by a repository.

    Supports repositories containing one or multiple
    programming languages and provides language
    distribution statistics.
    """

    UNKNOWN_LANGUAGE = "Unknown"
    MIN_LANGUAGE_PERCENTAGE = 1.0

    def analyze(
        self,
        scanned_files: list[RepositoryFileModel],
    ) -> LanguageAnalysis:

        started = time.perf_counter()

        counter: Counter[str] = Counter()

        for file in scanned_files:

            language = (
                file.language
                or self.UNKNOWN_LANGUAGE
            )

            counter[language] += 1

        total_files = sum(counter.values())

        languages: list[LanguageStat] = []

        for language, count in counter.most_common():

            percentage = (
                round(
                    (count / total_files) * 100,
                    2,
                )
                if total_files
                else 0.0
            )

            if (
                language != self.UNKNOWN_LANGUAGE
                and percentage < self.MIN_LANGUAGE_PERCENTAGE
            ):
                continue

            languages.append(
                LanguageStat(
                    language=language,
                    files=count,
                    percentage=percentage,
                )
            )

        known_languages = [
            lang
            for lang in languages
            if lang.language != self.UNKNOWN_LANGUAGE
        ]

        primary_language = (
            known_languages[0].language
            if known_languages
            else (
                languages[0].language
                if languages
                else None
            )
        )

        secondary_language = (
            known_languages[1].language
            if len(known_languages) > 1
            else None
        )

        unknown_files = counter.get(
            self.UNKNOWN_LANGUAGE,
            0,
        )

        analysis = LanguageAnalysis(
            total_languages=len(counter),
            primary_language=primary_language,
            secondary_language=secondary_language,
            has_multiple_languages=len(known_languages) > 1,
            known_languages=len(known_languages),
            unknown_files=unknown_files,
            languages=languages,
        )

        logger.info(
            (
                "Language analysis completed | "
                "files=%d "
                "known=%d "
                "unknown=%d "
                "primary=%s "
                "time=%.2f ms"
            ),
            total_files,
            analysis.known_languages,
            analysis.unknown_files,
            analysis.primary_language,
            (time.perf_counter() - started) * 1000,
        )

        return analysis