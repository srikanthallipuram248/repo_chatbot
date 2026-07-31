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

        try:

            logger.info(
                "Starting repository processing: %s",
                repository.id,
            )

            connector = ConnectorFactory.get(
                repository.source_type,
            )

            self._update_status(
                repository,
                RepositoryStatus.CLONING,
            )

            local_path = connector.fetch(
                repository.source_url,
                repository.id,
            )

            repository.local_path = local_path
            self.repository_repository.update(repository)

            logger.info(
                "Repository cloned successfully: %s",
                local_path,
            )

            self._update_status(
                repository,
                RepositoryStatus.SCANNING,
            )

            analysis_result = self.analysis_service.analyze(
                repository.id,
                local_path,
            )

            parsed_modules = analysis_result["parsed_modules"]

            logger.info(
                "Repository scanning completed. Total modules: %s",
                len(parsed_modules),
            )

            self._update_status(
                repository,
                RepositoryStatus.INDEXING,
            )

            total_chunks = 0

            for parsed in parsed_modules:

                chunks = self.chunk_builder.build(
                    repository.id,
                    parsed.file_path,
                    parsed,
                )
                
                total_chunks += len(chunks)

                self.index_service.index_chunks(chunks)

            logger.info(
                "Indexed %s chunks.",
                total_chunks,
            )

            self._update_status(
                repository,
                RepositoryStatus.COMPLETED,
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

            self.repository_repository.db.rollback()

            try:
                self._update_status(
                    repository,
                    RepositoryStatus.FAILED,
                )

            except Exception:

                logger.exception(
                    "Unable to update repository status to FAILED: %s",
                    repository.id,
                )

            raise

    def _update_status(
        self,
        repository: RepositoryModel,
        status: RepositoryStatus,
    ) -> None:

        repository.status = status.value

        self.repository_repository.update(repository)