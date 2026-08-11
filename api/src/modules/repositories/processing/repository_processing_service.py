from __future__ import annotations

import logging
import shutil
from pathlib import Path
from typing import Any
from uuid import UUID

from sqlalchemy.exc import SQLAlchemyError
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
from src.modules.repositories.models.repository_analysis_model import (
    RepositoryAnalysisModel,
)
from src.modules.repositories.models.repository_file_model import (
    RepositoryFileModel,
)
from src.modules.repositories.models.repository_model import (
    RepositoryModel,
)
from src.modules.repositories.repositories.repository_file_repository import (
    RepositoryFileRepository,
)
from src.modules.repositories.repositories.repository_repository import (
    RepositoryRepository,
)


logger = logging.getLogger(__name__)


class RepositoryProcessingService:
    """
    End-to-end repository ingestion pipeline.

    Pipeline:

        Source
          ↓
        Connector
          ↓
        Clone
          ↓
        Scan
          ↓
        Parse
          ↓
        Analyze
          ↓
        Chunk
          ↓
        Embed
          ↓
        Qdrant
          ↓
        Validate
          ↓
        Persist metadata
          ↓
        READY

    Repository-specific information is always obtained dynamically
    from the RepositoryModel and analysis results.
    """

    # ------------------------------------------------------------
    # Progress ranges
    # ------------------------------------------------------------

    CLONING_START = 0
    CLONING_END = 10

    SCANNING_START = 10
    SCANNING_END = 25

    PARSING_START = 25
    PARSING_END = 45

    ANALYSIS_START = 45
    ANALYSIS_END = 55

    CHUNKING_START = 55
    CHUNKING_END = 62

    EMBEDDING_START = 62
    EMBEDDING_END = 85

    INDEXING_START = 85
    INDEXING_END = 99

    COMPLETED_PROGRESS = 100

    # ------------------------------------------------------------
    # Storage
    # ------------------------------------------------------------

    PROCESSING_ROOT = Path(
        "storage",
        "repository_processing",
    )

    FINAL_ROOT = Path(
        "storage",
        "repositories",
    )

    # ------------------------------------------------------------
    # Constructor
    # ------------------------------------------------------------

    def __init__(
        self,
        db: Session,
        embedding_service: Any,
        qdrant_service: Any,
    ) -> None:
        self.db = db

        self.repository_repository = RepositoryRepository(
            db,
        )

        self.file_repository = RepositoryFileRepository(
            db,
        )

        self.analysis_service = RepositoryAnalysisService(
            db,
        )

        self.chunk_builder = CodeChunkBuilder()

        self.index_service = RepositoryIndexService(
            embedding_service=embedding_service,
            qdrant_service=qdrant_service,
        )

        self.qdrant_service = qdrant_service

    # ============================================================
    # Main Processing
    # ============================================================

    def process(
        self,
        repository: RepositoryModel,
    ) -> None:
        repository_id = repository.id

        processing_root = (
            self.PROCESSING_ROOT
            / str(repository_id)
        ).resolve()

        final_root = (
            self.FINAL_ROOT
            / str(repository_id)
        ).resolve()

        scanned_files: list[RepositoryFileModel] = []
        parsed_modules: list[Any] = []
        analysis: dict[str, Any] = {}

        processing_completed = False

        try:
            logger.info(
                "==================================================",
            )

            logger.info(
                "Repository processing started | repository=%s",
                repository_id,
            )

            logger.info(
                "Source type=%s",
                repository.source_type,
            )

            logger.info(
                "Source URL=%s",
                repository.source_url,
            )

            logger.info(
                "==================================================",
            )

            # ====================================================
            # STEP 1
            # Prepare workspace
            # ====================================================

            self._update_status(
                repository_id=repository_id,
                status=RepositoryStatus.CLONING,
                progress=2,
                current_step="Preparing repository workspace",
            )

            self._cleanup_path(
                processing_root,
            )

            processing_root.mkdir(
                parents=True,
                exist_ok=True,
            )

            # ====================================================
            # STEP 2
            # Resolve connector
            # ====================================================

            connector = ConnectorFactory.get(
                repository.source_type,
            )

            logger.info(
                "Connector resolved | repository=%s connector=%s",
                repository_id,
                connector.__class__.__name__,
            )

            # ====================================================
            # STEP 3
            # Clone / Fetch
            # ====================================================

            self._update_status(
                repository_id=repository_id,
                status=RepositoryStatus.CLONING,
                progress=5,
                current_step="Cloning repository",
            )

            local_path = connector.fetch(
                repository.source_url,
                repository_id,
            )

            if not local_path:
                raise RuntimeError(
                    "Repository connector returned an empty local path.",
                )

            local_repository_path = Path(
                local_path,
            ).resolve()

            if not local_repository_path.exists():
                raise RuntimeError(
                    "Repository connector returned a path "
                    "that does not exist.",
                )

            if not local_repository_path.is_dir():
                raise RuntimeError(
                    "Repository connector returned a path "
                    "that is not a directory.",
                )

            logger.info(
                "Repository cloned successfully | "
                "repository=%s | path=%s",
                repository_id,
                local_repository_path,
            )

            self._update_status(
                repository_id=repository_id,
                status=RepositoryStatus.CLONING,
                progress=10,
                current_step="Repository downloaded successfully",
            )

            # ====================================================
            # STEP 4
            # Scan + Parse + Analyze
            # ====================================================

            self._update_status(
                repository_id=repository_id,
                status=RepositoryStatus.SCANNING,
                progress=self.SCANNING_START,
                current_step="Scanning repository files",
            )

            logger.info(
                "Repository analysis started | repository=%s",
                repository_id,
            )

            analysis_result = self.analysis_service.analyze(
                repository_id,
                str(local_repository_path),
            )

            if not analysis_result:
                raise RuntimeError(
                    "Repository analysis returned no result.",
                )

            scanned_files = (
                analysis_result.get(
                    "scanned_files",
                    [],
                )
                or []
            )

            parsed_modules = (
                analysis_result.get(
                    "parsed_modules",
                    [],
                )
                or []
            )

            analysis = (
                analysis_result.get(
                    "analysis",
                    {},
                )
                or {}
            )

            logger.info(
                "Repository scan completed | "
                "repository=%s | files=%d",
                repository_id,
                len(scanned_files),
            )

            self._update_status(
                repository_id=repository_id,
                status=RepositoryStatus.SCANNING,
                progress=self.SCANNING_END,
                current_step=(
                    f"Scanned {len(scanned_files)} repository files"
                ),
            )

            self._update_status(
                repository_id=repository_id,
                status=RepositoryStatus.PARSING,
                progress=self.PARSING_START,
                current_step="Parsing source files",
            )

            self._update_status(
                repository_id=repository_id,
                status=RepositoryStatus.PARSING,
                progress=self.PARSING_END,
                current_step=(
                    f"Parsed {len(parsed_modules)} source modules"
                ),
            )

            self._update_status(
                repository_id=repository_id,
                status=RepositoryStatus.INDEXING,
                progress=self.ANALYSIS_START,
                current_step="Analyzing repository architecture",
            )

            logger.info(
                "Repository analysis completed | "
                "repository=%s | files=%d | modules=%d",
                repository_id,
                len(scanned_files),
                len(parsed_modules),
            )

            self._update_status(
                repository_id=repository_id,
                status=RepositoryStatus.INDEXING,
                progress=self.ANALYSIS_END,
                current_step="Repository architecture analysis completed",
            )

            # ====================================================
            # Validate
            # ====================================================

            if not scanned_files and not parsed_modules:
                raise RuntimeError(
                    "Repository contains no supported source files.",
                )

            # ====================================================
            # STEP 5
            # Build chunks
            # ====================================================

            self._update_status(
                repository_id=repository_id,
                status=RepositoryStatus.INDEXING,
                progress=self.CHUNKING_START,
                current_step="Building repository code chunks",
            )

            all_chunks: list[Any] = []

            total_modules = len(
                parsed_modules,
            )

            if total_modules == 0:
                raise RuntimeError(
                    "Repository contains no parsed source modules.",
                )

            for module_index, parsed_module in enumerate(
                parsed_modules,
                start=1,
            ):
                file_path = parsed_module.file_path

                try:
                    chunks = self.chunk_builder.build(
                        repository_id=repository_id,
                        file_path=file_path,
                        parsed_module=parsed_module,
                    )

                    if chunks:
                        all_chunks.extend(
                            chunks,
                        )

                except Exception:
                    logger.exception(
                        "Chunk generation failed | "
                        "repository=%s | file=%s",
                        repository_id,
                        file_path,
                    )

                progress = self._calculate_progress(
                    completed=module_index,
                    total=total_modules,
                    start=self.CHUNKING_START,
                    end=self.CHUNKING_END,
                )

                self._update_status(
                    repository_id=repository_id,
                    status=RepositoryStatus.INDEXING,
                    progress=progress,
                    current_step=(
                        "Building repository code chunks "
                        f"({module_index}/{total_modules} files)"
                    ),
                )

            total_chunks = len(
                all_chunks,
            )

            logger.info(
                "Chunk generation completed | "
                "repository=%s | chunks=%d",
                repository_id,
                total_chunks,
            )

            if total_chunks == 0:
                raise RuntimeError(
                    "Repository analysis produced no "
                    "indexable code chunks.",
                )

            # ====================================================
            # STEP 6
            # Embedding + Qdrant
            # ====================================================

            self._update_status(
                repository_id=repository_id,
                status=RepositoryStatus.INDEXING,
                progress=self.EMBEDDING_START,
                current_step=(
                    "Generating embeddings "
                    f"(0/{total_chunks} chunks)"
                ),
            )

            logger.info(
                "Repository embedding/indexing started | "
                "repository=%s | chunks=%d",
                repository_id,
                total_chunks,
            )

            def on_index_progress(
                indexed: int,
                total: int,
                current_step: str,
            ) -> None:
                """
                Receive progress from RepositoryIndexService.

                RepositoryIndexService reports completed indexed
                chunks. Convert that value into the 62-99 range.
                """

                safe_total = max(
                    total,
                    1,
                )

                progress = self._calculate_progress(
                    completed=indexed,
                    total=safe_total,
                    start=self.EMBEDDING_START,
                    end=self.INDEXING_END,
                )

                self._update_status(
                    repository_id=repository_id,
                    status=RepositoryStatus.INDEXING,
                    progress=progress,
                    current_step=current_step,
                )

            indexed_chunks = (
                self.index_service.index_chunks(
                    all_chunks,
                    progress_callback=on_index_progress,
                )
            )

            logger.info(
                "Repository indexing returned | "
                "repository=%s | indexed=%d | expected=%d",
                repository_id,
                indexed_chunks,
                total_chunks,
            )

            # ====================================================
            # STEP 7
            # Validate indexing
            # ====================================================

            if indexed_chunks != total_chunks:
                raise RuntimeError(
                    "Repository indexing incomplete. "
                    f"indexed={indexed_chunks} "
                    f"expected={total_chunks}",
                )

            if indexed_chunks <= 0:
                raise RuntimeError(
                    "Repository indexing produced zero vectors.",
                )

            self._update_status(
                repository_id=repository_id,
                status=RepositoryStatus.INDEXING,
                progress=99,
                current_step="Index verified; saving repository metadata",
            )

            # ====================================================
            # STEP 8
            # Persist metadata
            # ====================================================

            self._persist_final_metadata(
                repository=repository,
                local_path=str(local_repository_path),
                scanned_files=scanned_files,
                analysis=analysis,
            )

            # ====================================================
            # STEP 9
            # Completed
            # ====================================================

            self._update_status(
                repository_id=repository_id,
                status=RepositoryStatus.COMPLETED,
                progress=self.COMPLETED_PROGRESS,
                current_step="Repository processing completed",
            )

            processing_completed = True

            logger.info(
                "==================================================",
            )

            logger.info(
                "Repository processing completed successfully",
            )

            logger.info(
                "Repository : %s",
                repository_id,
            )

            logger.info(
                "Files      : %d",
                len(scanned_files),
            )

            logger.info(
                "Modules    : %d",
                len(parsed_modules),
            )

            logger.info(
                "Chunks     : %d",
                total_chunks,
            )

            logger.info(
                "Indexed    : %d",
                indexed_chunks,
            )

            logger.info(
                "==================================================",
            )

        except Exception as exc:
            logger.exception(
                "Repository processing failed | repository=%s",
                repository_id,
            )

            # ----------------------------------------------------
            # Clean Qdrant only if processing failed
            # ----------------------------------------------------

            try:
                self.qdrant_service.delete_repository_vectors(
                    str(repository_id),
                )
            except Exception:
                logger.exception(
                    "Failed to cleanup repository vectors | "
                    "repository=%s",
                    repository_id,
                )

            # ----------------------------------------------------
            # Cleanup processing workspace
            # ----------------------------------------------------

            self._cleanup_path(
                processing_root,
            )

            # ----------------------------------------------------
            # Never expose an incomplete final repository
            # ----------------------------------------------------

            if not processing_completed:
                self._cleanup_path(
                    final_root,
                )

            # ----------------------------------------------------
            # Persist FAILED state
            # ----------------------------------------------------

            try:
                message = (
                    str(exc).strip()
                    or "Repository processing failed."
                )

                self._update_status(
                    repository_id=repository_id,
                    status=RepositoryStatus.FAILED,
                    progress=100,
                    current_step=message[:255],
                )

            except Exception:
                logger.exception(
                    "Unable to persist FAILED status | "
                    "repository=%s",
                    repository_id,
                )

            raise

    # ============================================================
    # Final Metadata
    # ============================================================

    def _persist_final_metadata(
        self,
        *,
        repository: RepositoryModel,
        local_path: str,
        scanned_files: list[RepositoryFileModel],
        analysis: dict[str, Any],
    ) -> None:
        """
        Persist repository metadata only after indexing succeeds.
        """

        repository_id = repository.id

        try:
            repository.local_path = local_path
            repository.status = RepositoryStatus.INDEXING.value
            repository.progress = 99
            repository.current_step = (
                "Repository indexed; saving final metadata"
            )

            self.db.add(
                repository,
            )

            # ----------------------------------------------------
            # Repository files
            # ----------------------------------------------------

            if scanned_files:
                self.db.add_all(
                    scanned_files,
                )

            # ----------------------------------------------------
            # Repository analysis
            # ----------------------------------------------------

            existing_analysis = (
                self.db.query(
                    RepositoryAnalysisModel,
                )
                .filter(
                    RepositoryAnalysisModel.repository_id
                    == repository_id,
                )
                .one_or_none()
            )

            serialized_analysis = (
                self.analysis_service._serialize(
                    analysis,
                )
            )

            if existing_analysis:
                existing_analysis.analysis = (
                    serialized_analysis
                )
            else:
                self.db.add(
                    RepositoryAnalysisModel(
                        repository_id=repository_id,
                        analysis=serialized_analysis,
                        ai_summary=None,
                    )
                )

            self.db.commit()

            logger.info(
                "Repository metadata persisted | repository=%s",
                repository_id,
            )

        except SQLAlchemyError:
            self.db.rollback()

            logger.exception(
                "Failed to persist repository metadata | "
                "repository=%s",
                repository_id,
            )

            raise

    # ============================================================
    # Status
    # ============================================================

    def _update_status(
        self,
        *,
        repository_id: UUID,
        status: RepositoryStatus,
        progress: int,
        current_step: str,
    ) -> None:
        """
        Persist repository processing status.
        """

        safe_progress = max(
            0,
            min(
                100,
                int(progress),
            ),
        )

        safe_step = (
            current_step.strip()
            if current_step
            else ""
        )

        self.repository_repository.update_status_and_progress(
            repository_id,
            status=status,
            progress=safe_progress,
            current_step=safe_step[:255],
        )

        logger.info(
            "Repository status | "
            "repository=%s | status=%s | progress=%d | step=%s",
            repository_id,
            status.value,
            safe_progress,
            safe_step[:255],
        )

    # ============================================================
    # Progress
    # ============================================================

    @staticmethod
    def _calculate_progress(
        *,
        completed: int,
        total: int,
        start: int,
        end: int,
    ) -> int:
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

    # ============================================================
    # Cleanup
    # ============================================================

    @staticmethod
    def _cleanup_path(
        path: Path,
    ) -> None:
        """
        Safely remove a repository workspace.
        """

        try:
            if path.is_dir():
                shutil.rmtree(
                    path,
                    ignore_errors=True,
                )

            elif path.exists():
                path.unlink(
                    missing_ok=True,
                )

        except Exception:
            logger.exception(
                "Failed to cleanup repository path | path=%s",
                path,
            )