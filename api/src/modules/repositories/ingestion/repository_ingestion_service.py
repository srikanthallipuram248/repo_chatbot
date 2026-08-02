from __future__ import annotations

from time import perf_counter

from sqlalchemy.orm import Session

from src.core.logging import get_logger
from src.modules.repositories.analysis.repository_analysis_service import (
    RepositoryAnalysisService,
)
from src.modules.repositories.chunking.code_chunk_builder import (
    CodeChunkBuilder,
)
from src.modules.repositories.enums.repository_status import (
    RepositoryStatus,
)
from src.modules.repositories.indexing.repository_index_service import (
    RepositoryIndexService,
)
from src.modules.repositories.repositories.repository_repository import (
    RepositoryRepository,
)

logger = get_logger(__name__)


class RepositoryIngestionService:
    """
    Complete repository ingestion pipeline.

    Pipeline
    --------
        Clone Repository
              │
              ▼
        Scan Repository
              │
              ▼
        Parse Source Code
              │
              ▼
        Analyze Repository
              │
              ▼
        Build Code Chunks
              │
              ▼
        Generate Embeddings
              │
              ▼
        Store in Qdrant
              │
              ▼
           COMPLETED
    """

    def __init__(
        self,
        db: Session,
        embedding_service,
        qdrant_service,
    ) -> None:

        self.db = db

        self.repository_repository = RepositoryRepository(db)

        self.analysis_service = RepositoryAnalysisService(db)

        self.chunk_builder = CodeChunkBuilder()

        self.index_service = RepositoryIndexService(
            embedding_service=embedding_service,
            qdrant_service=qdrant_service,
        )

    def ingest(
        self,
        repository,
        repository_path: str,
    ) -> None:
        """
        Execute the complete repository ingestion pipeline.
        """

        started = perf_counter()

        logger.info("=" * 80)
        logger.info(
            "Starting repository ingestion | repository=%s",
            repository.id,
        )
        logger.info("=" * 80)

        try:

            # ==================================================
            # Step 1: Repository Analysis
            # ==================================================

            logger.info(
                "Step 1/3: Repository analysis started."
            )

            self.repository_repository.update_status(
                repository.id,
                RepositoryStatus.SCANNING,
            )

            analysis_result = self.analysis_service.analyze(
                repository_id=repository.id,
                repository_path=repository_path,
            )

            parsed_modules = analysis_result[
                "parsed_modules"
            ]

            analysis = analysis_result[
                "analysis"
            ]

            summary_prompt = analysis_result[
                "summary_prompt"
            ]

            logger.info(
                (
                    "Repository analysis completed | "
                    "modules=%d"
                ),
                len(parsed_modules),
            )

            # Prevent unused-variable warnings while keeping
            # the values available for future enhancements.
            _ = analysis
            _ = summary_prompt

            # ==================================================
            # Step 2: Build Code Chunks
            # ==================================================

            logger.info(
                "Step 2/3: Building code chunks."
            )

            self.repository_repository.update_status(
                repository.id,
                RepositoryStatus.INDEXING,
            )

            chunks = []

            for parsed_module in parsed_modules:

                chunks.extend(
                    self.chunk_builder.build(
                        repository_id=repository.id,
                        file_path=parsed_module.file_path,
                        parsed_module=parsed_module,
                    )
                )

            logger.info(
                (
                    "Chunk builder completed | "
                    "modules=%d chunks=%d"
                ),
                len(parsed_modules),
                len(chunks),
            )

            if not chunks:

                logger.warning(
                    (
                        "No code chunks generated "
                        "for repository=%s"
                    ),
                    repository.id,
                )

                self.repository_repository.update_status(
                    repository.id,
                    RepositoryStatus.COMPLETED,
                )

                logger.info(
                    "Repository ingestion completed (no chunks)."
                )

                return

            # ==================================================
            # Step 3: Vector Indexing
            # ==================================================

            logger.info(
                "Step 3/3: Indexing code chunks."
            )

            self.index_service.index_chunks(
                chunks,
            )

            logger.info(
                (
                    "Vector indexing completed | "
                    "indexed_chunks=%d"
                ),
                len(chunks),
            )

            # ==================================================
            # Completed
            # ==================================================

            self.repository_repository.update_status(
                repository.id,
                RepositoryStatus.COMPLETED,
            )

            logger.info("=" * 80)
            logger.info(
                (
                    "Repository ingestion completed | "
                    "repository=%s "
                    "duration=%.2fs"
                ),
                repository.id,
                perf_counter() - started,
            )
            logger.info("=" * 80)

        except Exception:

            logger.exception(
                (
                    "Repository ingestion failed | "
                    "repository=%s"
                ),
                repository.id,
            )

            self.repository_repository.update_status(
                repository.id,
                RepositoryStatus.FAILED,
            )

            raise