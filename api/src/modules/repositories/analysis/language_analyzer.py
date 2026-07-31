from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from src.modules.repositories.models.repository_file_model import (
    RepositoryFileModel,
)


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
    languages: list[LanguageStat]


class LanguageAnalyzer:
    """
    Analyze programming languages used in a repository.
    """

    def analyze(
        self,
        scanned_files: list[RepositoryFileModel],
    ) -> LanguageAnalysis:

        counter: Counter[str] = Counter()

        for file in scanned_files:

            language = file.language or "Unknown"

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

            languages.append(
                LanguageStat(
                    language=language,
                    files=count,
                    percentage=percentage,
                )
            )

        return LanguageAnalysis(
            total_languages=len(counter),
            primary_language=(
                languages[0].language
                if languages
                else None
            ),
            languages=languages,
        )