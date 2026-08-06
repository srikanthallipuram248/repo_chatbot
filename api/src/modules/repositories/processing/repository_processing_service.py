from __future__ import annotations

import logging

from sqlalchemy.orm import Session

from src.modules.repositories.analysis.repository_analysis_service import (
    RepositoryAnalysisService,
)
from src.modules.repositories.chunking.code_chunk_builder import (
    CodeChunkBuilder,
)
from src.modules.repositories.connectors.connector_factory import (
    ConnectorFactory,
)
from src.modules.repositories.enums.repository_status import (
    RepositoryStatus,
)
from src.modules.repositories.indexing.repository_index_service import (
    RepositoryIndexService,
)
from src.modules.repositories.models.repository_model import (
    RepositoryModel,
)
from src.modules.repositories.repositories.repository_repository import (
    RepositoryRepository,
)

logger = logging.getLogger(__name__)


class RepositoryProcessingService:
    """
    Complete repository processing pipeline.

    Pipeline:

        Clone Repository
              │
              ▼
        Scan / Parse
              │
              ▼
        Analyze
              │
              ▼
        Build Chunks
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
    ):
        self.repository_repository = RepositoryRepository(db)

        self.analysis_service = RepositoryAnalysisService(db)

        self.chunk_builder = CodeChunkBuilder()

        self.index_service = RepositoryIndexService(
            embedding_service=embedding_service,
            qdrant_service=qdrant_service,
        )

    def process(
        self,
        repository: RepositoryModel,
    ) -> None:

        print("\n")
        print("RepositoryProcessingService.process() STARTED")
        print(repository.id)
        print("\n")
    
        try:

            logger.info(
                "Starting repository processing: %s",
                repository.id,
            )

            connector = ConnectorFactory.get(
                repository.source_type,
            )

            self.repository_repository.update_status(
                repository.id,
                RepositoryStatus.CLONING,
            )


            print("========== STEP 1 ==========")

            local_path = connector.fetch(
                repository.source_url,
                repository.id,
            )

            print("Connector returned:", local_path)

            print("========== STEP 2 ==========")

            self.repository_repository.update_local_path(
                repository.id,
                local_path,
            )

            print("Local path saved")

            logger.info("STEP 3 - Repository analysis started.")

            self.repository_repository.update_status(
                repository.id,
                RepositoryStatus.SCANNING,
            )

            analysis_result = self.analysis_service.analyze(
                repository.id,
                local_path,
            )

            print("\n========== AFTER ANALYSIS ==========")

            print("analysis_result type:", type(analysis_result))

            print("analysis_result keys:", analysis_result.keys())

            print("Analysis completed")


            self.repository_repository.update_status(
                repository.id,
                RepositoryStatus.SCANNING,
            )

            parsed_modules = analysis_result["parsed_modules"]

            print("Parsed modules:", len(parsed_modules))

            logger.info(
                "Repository analysis completed. Parsed modules=%d",
                len(parsed_modules),
            )

            self.repository_repository.update_status(
                repository.id,
                RepositoryStatus.INDEXING,
            )

            total_chunks = 0

            for parsed_module in parsed_modules:

                print("----------------------------------")
                print("Module:", parsed_module.file_path)

                chunks = self.chunk_builder.build(
                    repository_id=repository.id,
                    file_path=parsed_module.file_path,
                    parsed_module=parsed_module,
                )

                print("Chunks:", len(chunks))

                print("Chunks created:", len(chunks))


                if not chunks:
                    continue

                indexed = self.index_service.index_chunks(
                    chunks,
                )

                total_chunks += indexed

            logger.info(
                "Indexed %d chunks.",
                total_chunks,
            )

            self.repository_repository.update_status(
                repository.id,
                RepositoryStatus.COMPLETED,
            )

            logger.info(
                (
                    "Repository Summary | "
                    "repository=%s "
                    "modules=%d "
                    "indexed_chunks=%d"
                ),
                repository.id,
                len(parsed_modules),
                total_chunks,
            )

            logger.info(
                "Repository processing completed successfully: %s",
                repository.id,
            )

        except Exception:

            logger.exception(
                "Repository processing failed: %s",
                repository.id,
            )

            try:

                self.repository_repository.update_status(
                    repository.id,
                    RepositoryStatus.FAILED,
                )

            except Exception:

                logger.exception(
                    "Unable to update repository status to FAILED: %s",
                    repository.id,
                )

            raise