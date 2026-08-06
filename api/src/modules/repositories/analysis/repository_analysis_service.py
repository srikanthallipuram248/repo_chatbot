from __future__ import annotations

import logging
from dataclasses import asdict, is_dataclass
from enum import Enum
from pathlib import Path
from uuid import UUID

from sqlalchemy.orm import Session
from collections.abc import Mapping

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
from src.modules.repositories.scanner.repository_scanner import (
    RepositoryScanner,
)

logger = logging.getLogger(__name__)


class RepositoryAnalysisService:

    def __init__(
        self,
        db: Session,
    ):
        self.db = db

        self.scanner = RepositoryScanner()
        self.parser = ParserEngine()

        self.file_repository = RepositoryFileRepository(db)
        self.analysis_repository = RepositoryAnalysisRepository(db)

        self.statistics_analyzer = StatisticsAnalyzer()
        self.language_analyzer = LanguageAnalyzer()
        self.framework_analyzer = FrameworkAnalyzer()
        self.architecture_analyzer = ArchitectureAnalyzer()
        self.dependency_analyzer = DependencyAnalyzer()
        self.health_analyzer = HealthAnalyzer()
        self.summary_generator = AISummaryGenerator()

    def analyze(
        self,
        repository_id: UUID,
        repository_path: str,
    ) -> dict:

        logger.info("=" * 80)
        logger.info(
            "Starting repository analysis: %s",
            repository_id,
        )
        logger.info("=" * 80)

        root = Path(repository_path)
        
        print("\n========== ANALYSIS START ==========")
        print("Repository:", repository_id)
        print("Repository Path:", repository_path)
        print("====================================\n")

        print("1. Starting repository scan")

        scanned_files = self._scan_repository(
            repository_id,
            repository_path,
        )
        
        print("\n========== SCANNED FILES ==========")
        print("Count:", len(scanned_files))

        for file in scanned_files[:10]:
            print(file.path)

        print("===================================")

        print("3. Starting parser")

        parsed_modules = self._parse_repository(
            repository_id,
            root,
            scanned_files,
        )
        
        print("\n========== PARSED MODULES ==========")
        print("Count:", len(parsed_modules))
        print("===================================")
        print("Parsed modules:", len(parsed_modules))

        print("5. Running analysis pipeline")

        analysis = self._run_analysis_pipeline(
            repository_path,
            scanned_files,
            parsed_modules,
        )

        print("6. Analysis pipeline completed")

        summary_prompt = self.summary_generator.build_prompt(
            repository_name=root.name,
            statistics=analysis["statistics"],
            languages=analysis["languages"],
            frameworks=analysis["frameworks"],
            architecture=analysis["architecture"],
            dependencies=analysis["dependencies"],
            health=analysis["health"],
        )

        print("7. Saving analysis")

        self._save_analysis(
            repository_id,
            analysis,
        )

        print("8. Analysis saved")

        logger.info("=" * 80)
        logger.info(
            "Repository analysis completed: %s",
            repository_id,
        )
        logger.info("=" * 80)

        return {
            "parsed_modules": parsed_modules,
            "analysis": analysis,
            "summary_prompt": summary_prompt,
        }

    def _scan_repository(
        self,
        repository_id: UUID,
        repository_path: str,
    ) -> list[RepositoryFileModel]:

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

    def _parse_repository(
        self,
        repository_id: UUID,
        root: Path,
        scanned_files: list[RepositoryFileModel],
    ) -> list[ParsedModule]:

        parsed_modules = []

        parsed_count = 0
        failed_count = 0

        for file in scanned_files:

            file_path = root / file.path

            try:

                parsed_module = self.parser.parse(
                    file_path,
                )

                if parsed_module is None:
                    continue

                parsed_modules.append(parsed_module)
                parsed_count += 1

            except Exception:

                failed_count += 1

                logger.exception(
                    "Failed parsing file '%s' in repository '%s'",
                    file_path,
                    repository_id,
                )

        logger.info(
            "Parsing completed. Parsed=%d Failed=%d",
            parsed_count,
            failed_count,
        )

        return parsed_modules

    def _run_analysis_pipeline(
        self,
        repository_path: str,
        scanned_files: list[RepositoryFileModel],
        parsed_modules: list[ParsedModule],
    ) -> dict:

        logger.info("Running statistics analyzer...")

        statistics = self.statistics_analyzer.analyze(
            repository_path=repository_path,
            scanned_files=scanned_files,
            parsed_modules=parsed_modules,
        )
        
        print("\n========== STATISTICS ==========")
        print(statistics)
        print("================================")

        logger.info("Running language analyzer...")

        languages = self.language_analyzer.analyze(
            scanned_files=scanned_files,
        )
        
        print("\n========== LANGUAGES ==========")
        print(languages)
        print("================================")

        logger.info("Running framework analyzer...")

        frameworks = self.framework_analyzer.analyze(
            repository_path=repository_path,
        )

        logger.info("Running architecture analyzer...")

        architecture = self.architecture_analyzer.analyze(
            repository_path=repository_path,
        )
        
        print("\n========== ARCHITECTURE ==========")
        print(architecture)
        print("================================")

        logger.info("Running dependency analyzer...")

        dependencies = self.dependency_analyzer.analyze(
            parsed_modules=parsed_modules,
        )

        logger.info("Running health analyzer...")

        health = self.health_analyzer.analyze(
            repository_path=repository_path,
            scanned_files=scanned_files,
            parsed_modules=parsed_modules,
        )
        
        print("\n========== HEALTH ==========")
        print(health)
        print("================================")

        return {
            "statistics": statistics,
            "languages": languages,
            "frameworks": frameworks,
            "architecture": architecture,
            "dependencies": dependencies,
            "health": health,
        }

    def _serialize(self, value):

        if is_dataclass(value):
            return self._serialize(asdict(value))

        if isinstance(value, Mapping):
            return {
                str(key): self._serialize(val)
                for key, val in value.items()
            }

        if isinstance(value, (list, tuple, set)):
            return [self._serialize(v) for v in value]

        if isinstance(value, Path):
            return str(value)

        if isinstance(value, UUID):
            return str(value)

        if isinstance(value, Enum):
            return value.value

        if isinstance(value, (str, int, float, bool)) or value is None:
            return value

        raise TypeError(
            f"Unsupported type during serialization: {type(value)!r} -> {value!r}"
        )

    def _save_analysis(
        self,
        repository_id: UUID,
        analysis: dict,
    ) -> None:

        logger.info(
            "Saving repository analysis...",
        )

        serialized_analysis = self._serialize(
            analysis,
        )

        existing = self.analysis_repository.get_by_repository_id(
            repository_id,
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