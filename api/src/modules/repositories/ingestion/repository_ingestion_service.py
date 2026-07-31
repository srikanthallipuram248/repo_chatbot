from sqlalchemy.orm import Session

from src.modules.repositories.enums.repository_status import (
    RepositoryStatus,
)
from src.modules.repositories.repositories.repository_repository import (
    RepositoryRepository,
)
from src.modules.repositories.analysis.repository_analysis_service import (
    RepositoryAnalysisService,
)
from src.modules.repositories.chunking.code_chunk_builder import (
    CodeChunkBuilder,
)
from src.modules.repositories.indexing.repository_index_service import (
    RepositoryIndexService,
)


class RepositoryIngestionService:

    def __init__(
        self,
        db: Session,
        embedding_service,
        qdrant_service,
    ):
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
    ):

        repository.status = RepositoryStatus.SCANNING
        self.repository_repository.update(repository)

        parsed_modules = self.analysis_service.analyze(
            repository.id,
            repository_path,
        )

        repository.status = RepositoryStatus.INDEXING
        self.repository_repository.update(repository)

        chunks = []

        for parsed in parsed_modules:

            chunks.extend(
                self.chunk_builder.build(
                    repository_id=repository.id,
                    file_path=parsed.file_path,
                    parsed_module=parsed,
                )
            )

        self.index_service.index_chunks(chunks)

        repository.status = RepositoryStatus.COMPLETED
        self.repository_repository.update(repository)