from __future__ import annotations

import logging
from collections.abc import Mapping
from dataclasses import asdict, is_dataclass
from enum import Enum
from pathlib import Path
from uuid import UUID

from sqlalchemy.orm import Session

from src.modules.repositories.analysis.ai_summary_generator import (
    AISummaryGenerator,
)
from src.modules.repositories.analysis.architecture_analyzer import (
    ArchitectureAnalyzer,
)
from src.modules.repositories.analysis.dependency_analyzer import (
    DependencyAnalyzer,
)
from src.modules.repositories.analysis.framework_analyzer import (
    FrameworkAnalyzer,
)
from src.modules.repositories.analysis.health_analyzer import (
    HealthAnalyzer,
)
from src.modules.repositories.analysis.language_analyzer import (
    LanguageAnalyzer,
)
from src.modules.repositories.analysis.statistics_analyzer import (
    StatisticsAnalyzer,
)
from src.modules.repositories.enums.repository_status import (
    RepositoryStatus,
)
from src.modules.repositories.models.repository_file_model import (
    RepositoryFileModel,
)
from src.modules.repositories.parser.models.parsed_module import (
    ParsedModule,
)
from src.modules.repositories.parser.parser_engine import (
    ParserEngine,
)
from src.modules.repositories.repositories.repository_analysis_repository import (
    RepositoryAnalysisRepository,
)
from src.modules.repositories.repositories.repository_file_repository import (
    RepositoryFileRepository,
)
from src.modules.repositories.repositories.repository_repository import (
    RepositoryRepository,
)
from src.modules.repositories.scanner.repository_scanner import (
    RepositoryScanner,
)

logger = logging.getLogger(__name__)


class RepositoryAnalysisService:
    """
    Repository analysis service.

    Responsibilities
    ----------------
    - Scan repository files
    - Parse supported source files
    - Run repository analyzers
    - Persist repository analysis
    - Report scanning/parsing progress

    Repository-provider independent.

    GitHub, GitLab, Bitbucket, Azure DevOps, etc. are handled
    before this service through the connector layer.
    """

    # ============================================================
    # Progress ranges
    # ============================================================

    SCAN_START_PROGRESS = 20
    SCAN_COMPLETE_PROGRESS = 30

    PARSE_START_PROGRESS = 30
    PARSE_COMPLETE_PROGRESS = 50

    ANALYSIS_START_PROGRESS = 50
    ANALYSIS_COMPLETE_PROGRESS = 60

    def __init__(
        self,
        db: Session,
    ) -> None:
        self.db = db

        self.scanner = RepositoryScanner()
        self.parser = ParserEngine()

        self.repository_repository = RepositoryRepository(
            db,
        )

        self.file_repository = RepositoryFileRepository(
            db,
        )

        self.analysis_repository = RepositoryAnalysisRepository(
            db,
        )

        self.statistics_analyzer = StatisticsAnalyzer()
        self.language_analyzer = LanguageAnalyzer()
        self.framework_analyzer = FrameworkAnalyzer()
        self.architecture_analyzer = ArchitectureAnalyzer()
        self.dependency_analyzer = DependencyAnalyzer()
        self.health_analyzer = HealthAnalyzer()
        self.summary_generator = AISummaryGenerator()

    # ============================================================
    # Public API
    # ============================================================

    def analyze(
        self,
        repository_id: UUID,
        repository_path: str,
    ) -> dict:
        """
        Analyze a repository.

        Processing stages:

            SCANNING
                ↓
            PARSING
                ↓
            ANALYSIS
                ↓
            return parsed modules + analysis
        """

        logger.info(
            "Starting repository analysis: %s",
            repository_id,
        )

        root = Path(
            repository_path
        ).resolve()

        print(
            "\n========== ANALYSIS START =========="
        )
        print(
            "Repository:",
            repository_id,
        )
        print(
            "Repository Path:",
            repository_path,
        )
        print(
            "====================================\n"
        )

        # ========================================================
        # STEP 1 — SCANNING
        # ========================================================

        self._update_progress(
            repository_id=repository_id,
            status=RepositoryStatus.SCANNING,
            progress=self.SCAN_START_PROGRESS,
            current_step="Scanning repository files",
        )

        print(
            "1. Starting repository scan"
        )

        scanned_files = self._scan_repository(
            repository_id=repository_id,
            repository_path=repository_path,
        )

        print(
            "\n========== SCANNED FILES =========="
        )

        print(
            "Count:",
            len(scanned_files),
        )

        for file in scanned_files[:10]:
            print(file.path)

        print(
            "==================================="
        )

        self._update_progress(
            repository_id=repository_id,
            status=RepositoryStatus.SCANNING,
            progress=self.SCAN_COMPLETE_PROGRESS,
            current_step=(
                f"Repository scan completed "
                f"({len(scanned_files)} files)"
            ),
        )

        # ========================================================
        # STEP 2 — PARSING
        # ========================================================

        self._update_progress(
            repository_id=repository_id,
            status=RepositoryStatus.PARSING,
            progress=self.PARSE_START_PROGRESS,
            current_step=(
                f"Parsing source code "
                f"(0/{len(scanned_files)})"
            ),
        )

        print(
            "2. Starting parser"
        )

        parsed_modules = self._parse_repository(
            repository_id=repository_id,
            root=root,
            scanned_files=scanned_files,
        )

        print(
            "\n========== PARSED MODULES =========="
        )

        print(
            "Count:",
            len(parsed_modules),
        )

        print(
            "==================================="
        )

        self._update_progress(
            repository_id=repository_id,
            status=RepositoryStatus.PARSING,
            progress=self.PARSE_COMPLETE_PROGRESS,
            current_step=(
                f"Parsing completed "
                f"({len(parsed_modules)}/{len(scanned_files)} files)"
            ),
        )

        # ========================================================
        # STEP 3 — ANALYSIS
        # ========================================================

        self._update_progress(
            repository_id=repository_id,
            status=RepositoryStatus.PARSING,
            progress=self.ANALYSIS_START_PROGRESS,
            current_step="Running repository analysis",
        )

        print(
            "3. Running analysis pipeline"
        )

        analysis = self._run_analysis_pipeline(
            repository_path=repository_path,
            scanned_files=scanned_files,
            parsed_modules=parsed_modules,
        )

        print(
            "4. Analysis pipeline completed"
        )

        self._update_progress(
            repository_id=repository_id,
            status=RepositoryStatus.PARSING,
            progress=self.ANALYSIS_COMPLETE_PROGRESS,
            current_step="Repository analysis completed",
        )

        # ========================================================
        # STEP 4 — SUMMARY PROMPT
        # ========================================================

        summary_prompt = (
            self.summary_generator.build_prompt(
                repository_name=root.name,
                statistics=analysis["statistics"],
                languages=analysis["languages"],
                frameworks=analysis["frameworks"],
                architecture=analysis["architecture"],
                dependencies=analysis["dependencies"],
                health=analysis["health"],
            )
        )

        # ========================================================
        # STEP 5 — SAVE ANALYSIS
        # ========================================================

        print(
            "5. Saving analysis"
        )

        self._save_analysis(
            repository_id=repository_id,
            analysis=analysis,
        )

        print(
            "6. Analysis saved"
        )

        logger.info(
            "Repository analysis completed: %s",
            repository_id,
        )

        return {
            "parsed_modules": parsed_modules,
            "analysis": analysis,
            "summary_prompt": summary_prompt,
        }

    # ============================================================
    # Scanning
    # ============================================================

    def _scan_repository(
        self,
        repository_id: UUID,
        repository_path: str,
    ) -> list[RepositoryFileModel]:
        """
        Scan repository files and persist them.
        """

        logger.info(
            "Scanning repository: %s",
            repository_path,
        )

        scanned_files = self.scanner.scan(
            repository_id=repository_id,
            repository_path=repository_path,
        )

        logger.info(
            "Repository scan completed. Files=%d",
            len(scanned_files),
        )

        if scanned_files:
            self.file_repository.create_many(
                scanned_files,
            )

            logger.info(
                "Saved %d repository files.",
                len(scanned_files),
            )

        return scanned_files

    # ============================================================
    # Parsing
    # ============================================================

    def _parse_repository(
        self,
        repository_id: UUID,
        root: Path,
        scanned_files: list[RepositoryFileModel],
    ) -> list[ParsedModule]:
        """
        Parse repository files.

        Progress is updated after every processed file.
        """

        parsed_modules: list[ParsedModule] = []

        total_files = len(
            scanned_files
        )

        parsed_count = 0
        failed_count = 0
        processed_count = 0

        # --------------------------------------------------------
        # Empty repository
        # --------------------------------------------------------

        if total_files == 0:
            self._update_progress(
                repository_id=repository_id,
                status=RepositoryStatus.PARSING,
                progress=self.PARSE_COMPLETE_PROGRESS,
                current_step="No supported source files found",
            )

            return parsed_modules

        # --------------------------------------------------------
        # Parse files
        # --------------------------------------------------------

        for file in scanned_files:

            file_path = root / file.path

            processed_count += 1

            try:

                parsed_module = self.parser.parse(
                    file_path,
                )

                if parsed_module is not None:
                    parsed_modules.append(
                        parsed_module,
                    )

                    parsed_count += 1

            except Exception:

                failed_count += 1

                logger.exception(
                    (
                        "Failed parsing file '%s' "
                        "in repository '%s'"
                    ),
                    file_path,
                    repository_id,
                )

            # ----------------------------------------------------
            # Parsing progress
            #
            # 30% → 50%
            # ----------------------------------------------------

            progress = self._calculate_stage_progress(
                completed=processed_count,
                total=total_files,
                start=self.PARSE_START_PROGRESS,
                end=self.PARSE_COMPLETE_PROGRESS,
            )

            self._update_progress(
                repository_id=repository_id,
                status=RepositoryStatus.PARSING,
                progress=progress,
                current_step=(
                    "Parsing source code "
                    f"({processed_count}/{total_files})"
                ),
            )

        logger.info(
            (
                "Parsing completed. "
                "Parsed=%d Failed=%d Total=%d"
            ),
            parsed_count,
            failed_count,
            total_files,
        )

        return parsed_modules

    # ============================================================
    # Analysis Pipeline
    # ============================================================

    def _run_analysis_pipeline(
        self,
        repository_path: str,
        scanned_files: list[RepositoryFileModel],
        parsed_modules: list[ParsedModule],
    ) -> dict:
        """
        Run all repository analysis engines.

        This stage occupies the final parsing/analysis portion
        before indexing begins.
        """

        logger.info(
            "Running statistics analyzer..."
        )

        statistics = (
            self.statistics_analyzer.analyze(
                repository_path=repository_path,
                scanned_files=scanned_files,
                parsed_modules=parsed_modules,
            )
        )

        logger.info(
            "Running language analyzer..."
        )

        languages = (
            self.language_analyzer.analyze(
                scanned_files=scanned_files,
            )
        )

        logger.info(
            "Running framework analyzer..."
        )

        frameworks = (
            self.framework_analyzer.analyze(
                repository_path=repository_path,
            )
        )

        logger.info(
            "Running architecture analyzer..."
        )

        architecture = (
            self.architecture_analyzer.analyze(
                repository_path=repository_path,
            )
        )

        logger.info(
            "Running dependency analyzer..."
        )

        dependencies = (
            self.dependency_analyzer.analyze(
                parsed_modules=parsed_modules,
            )
        )

        logger.info(
            "Running health analyzer..."
        )

        health = (
            self.health_analyzer.analyze(
                repository_path=repository_path,
                scanned_files=scanned_files,
                parsed_modules=parsed_modules,
            )
        )

        return {
            "statistics": statistics,
            "languages": languages,
            "frameworks": frameworks,
            "architecture": architecture,
            "dependencies": dependencies,
            "health": health,
        }

    # ============================================================
    # Serialization
    # ============================================================

    def _serialize(
        self,
        value,
    ):
        """
        Convert analyzer output into JSON-compatible values.
        """

        if is_dataclass(value):
            return self._serialize(
                asdict(value),
            )

        if isinstance(
            value,
            Mapping,
        ):
            return {
                str(key): self._serialize(val)
                for key, val in value.items()
            }

        if isinstance(
            value,
            (list, tuple, set),
        ):
            return [
                self._serialize(v)
                for v in value
            ]

        if isinstance(
            value,
            Path,
        ):
            return str(value)

        if isinstance(
            value,
            UUID,
        ):
            return str(value)

        if isinstance(
            value,
            Enum,
        ):
            return value.value

        if isinstance(
            value,
            (
                str,
                int,
                float,
                bool,
            ),
        ) or value is None:
            return value

        raise TypeError(
            (
                "Unsupported type during serialization: "
                f"{type(value)!r} -> {value!r}"
            )
        )

    # ============================================================
    # Save Analysis
    # ============================================================

    def _save_analysis(
        self,
        repository_id: UUID,
        analysis: dict,
    ) -> None:
        """
        Save repository analysis.
        """

        logger.info(
            "Saving repository analysis..."
        )

        serialized_analysis = self._serialize(
            analysis,
        )

        existing = (
            self.analysis_repository.get_by_repository_id(
                repository_id,
            )
        )

        if existing:

            self.analysis_repository.update_analysis(
                repository_id=repository_id,
                analysis=serialized_analysis,
            )

        else:

            self.analysis_repository.create(
                repository_id=repository_id,
                analysis=serialized_analysis,
                ai_summary=None,
            )

    # ============================================================
    # Progress Helpers
    # ============================================================

    def _update_progress(
        self,
        *,
        repository_id: UUID,
        status: RepositoryStatus,
        progress: int,
        current_step: str,
    ) -> None:
        """
        Persist repository processing progress.

        Progress is always clamped to 0-100.
        """

        try:

            self.repository_repository.update_status_and_progress(
                repository_id,
                status=status,
                progress=progress,
                current_step=current_step,
            )

            logger.debug(
                (
                    "Repository progress updated | "
                    "repository=%s "
                    "status=%s "
                    "progress=%d "
                    "step=%s"
                ),
                repository_id,
                status.value,
                progress,
                current_step,
            )

        except Exception:

            # Progress reporting must never destroy repository
            # analysis itself.
            logger.exception(
                (
                    "Failed to update repository progress | "
                    "repository=%s"
                ),
                repository_id,
            )

    @staticmethod
    def _calculate_stage_progress(
        *,
        completed: int,
        total: int,
        start: int,
        end: int,
    ) -> int:
        """
        Calculate progress inside a stage.

        Example:

            start = 30
            end = 50
            completed = 50
            total = 100

            result = 40
        """

        if total <= 0:
            return end

        completed = max(
            0,
            min(
                completed,
                total,
            ),
        )

        ratio = completed / total

        progress = start + (
            ratio * (end - start)
        )

        return max(
            start,
            min(
                end,
                int(progress),
            ),
        )