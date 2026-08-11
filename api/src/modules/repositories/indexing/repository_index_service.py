from __future__ import annotations

from pathlib import Path
from time import perf_counter
from typing import Any, Callable

from src.core.logging import get_logger
from src.modules.repositories.chunking.code_chunk import CodeChunk

logger = get_logger(__name__)


# ============================================================
# Types
# ============================================================

IndexProgressCallback = Callable[
    [int, int, str],
    None,
]


class RepositoryIndexService:
    """
    Generic Repository Index Service.

    Responsibilities
    ----------------
    - Receive repository chunks
    - Generate embeddings in controlled batches
    - Build Qdrant vector points
    - Upload vectors to Qdrant
    - Report indexing progress

    Repository-source independent.

    Supported providers can include:

        - GitHub
        - GitLab
        - Bitbucket
        - Azure DevOps
        - Local repositories
        - Future providers

    The service only understands CodeChunk objects.
    """

    # ============================================================
    # Configuration
    # ============================================================

    EMBEDDING_BATCH_SIZE = 32

    UPSERT_BATCH_SIZE = 128

    def __init__(
        self,
        embedding_service: Any,
        qdrant_service: Any,
    ) -> None:
        self.embedding_service = embedding_service
        self.qdrant_service = qdrant_service

    # ============================================================
    # Public API
    # ============================================================

    def index_chunks(
        self,
        chunks: list[CodeChunk],
        progress_callback: IndexProgressCallback | None = None,
    ) -> int:
        """
        Generate embeddings and index repository chunks.

        Parameters
        ----------
        chunks:
            Repository CodeChunk objects.

        progress_callback:
            Optional callback invoked after every successful
            indexing batch.

            Signature:

                callback(
                    indexed_chunks,
                    total_chunks,
                    current_step,
                )

        Returns
        -------
        int
            Number of successfully indexed chunks.
        """

        if not chunks:
            logger.info(
                "Repository indexing skipped | no chunks"
            )

            self._notify_progress(
                progress_callback=progress_callback,
                indexed=0,
                total=0,
                current_step="No chunks to index",
            )

            return 0

        started = perf_counter()

        total_chunks = len(chunks)

        total_indexed = 0

        total_batches = (
            total_chunks
            + self.EMBEDDING_BATCH_SIZE
            - 1
        ) // self.EMBEDDING_BATCH_SIZE

        logger.info(
            "=================================================="
        )

        logger.info(
            "Repository indexing started"
        )

        logger.info(
            "Total chunks       : %d",
            total_chunks,
        )

        logger.info(
            "Embedding batch    : %d",
            self.EMBEDDING_BATCH_SIZE,
        )

        logger.info(
            "Qdrant batch       : %d",
            self.UPSERT_BATCH_SIZE,
        )

        logger.info(
            "Total batches      : %d",
            total_batches,
        )

        logger.info(
            "=================================================="
        )

        # ========================================================
        # Initial progress
        # ========================================================

        self._notify_progress(
            progress_callback=progress_callback,
            indexed=0,
            total=total_chunks,
            current_step=(
                "Generating embeddings and indexing "
                f"(0/{total_chunks} chunks)"
            ),
        )

        # ========================================================
        # Process embedding batches
        # ========================================================

        for batch_number, start in enumerate(
            range(
                0,
                total_chunks,
                self.EMBEDDING_BATCH_SIZE,
            ),
            start=1,
        ):

            batch = chunks[
                start : start + self.EMBEDDING_BATCH_SIZE
            ]

            end = start + len(batch)

            logger.info(
                "--------------------------------------------------"
            )

            logger.info(
                "Embedding batch %d/%d | "
                "chunks=%d-%d | "
                "batch_size=%d",
                batch_number,
                total_batches,
                start + 1,
                end,
                len(batch),
            )

            # ====================================================
            # Generate embeddings
            # ====================================================

            embedding_started = perf_counter()

            embeddings = self._generate_embeddings(
                batch,
                chunk_offset=start,
                total_chunks=total_chunks,
                progress_callback=progress_callback,
            )

            embedding_duration = (
                perf_counter()
                - embedding_started
            )

            logger.info(
                "Embedding completed | "
                "batch=%d/%d | "
                "embeddings=%d | "
                "duration=%.2fs",
                batch_number,
                total_batches,
                len(embeddings),
                embedding_duration,
            )

            # ====================================================
            # Validate embeddings
            # ====================================================

            if len(embeddings) != len(batch):
                raise RuntimeError(
                    "Embedding count does not match chunk count | "
                    f"expected={len(batch)} "
                    f"received={len(embeddings)}"
                )

            # ====================================================
            # Build Qdrant points
            # ====================================================

            points = self._build_points(
                chunks=batch,
                embeddings=embeddings,
                chunk_offset=start,
            )

            logger.info(
                "Qdrant points built | "
                "batch=%d/%d | "
                "points=%d",
                batch_number,
                total_batches,
                len(points),
            )

            if not points:
                logger.warning(
                    "No Qdrant points generated | "
                    "batch=%d/%d",
                    batch_number,
                    total_batches,
                )

                continue

            # ====================================================
            # Upload points
            # ====================================================

            qdrant_started = perf_counter()

            indexed = self._upsert_points(
                points,
            )

            qdrant_duration = (
                perf_counter()
                - qdrant_started
            )

            total_indexed += indexed

            # ====================================================
            # Progress
            # ====================================================

            processed = min(
                end,
                total_chunks,
            )

            progress = (
                processed
                / total_chunks
            ) * 100

            logger.info(
                "Indexing progress | "
                "batch=%d/%d | "
                "processed=%d/%d | "
                "indexed=%d | "
                "progress=%.1f%% | "
                "qdrant_duration=%.2fs",
                batch_number,
                total_batches,
                processed,
                total_chunks,
                total_indexed,
                progress,
                qdrant_duration,
            )

            # ----------------------------------------------------
            # Notify processing service
            # ----------------------------------------------------

            self._notify_progress(
                progress_callback=progress_callback,
                indexed=processed,
                total=total_chunks,
                current_step=(
                    "Generating embeddings and indexing "
                    f"({processed}/{total_chunks} chunks)"
                ),
            )

        # ========================================================
        # Final result
        # ========================================================

        duration = (
            perf_counter()
            - started
        )

        logger.info(
            "=================================================="
        )

        logger.info(
            "Repository indexing completed"
        )

        logger.info(
            "Total chunks : %d",
            total_chunks,
        )

        logger.info(
            "Indexed      : %d",
            total_indexed,
        )

        logger.info(
            "Duration     : %.2fs",
            duration,
        )

        logger.info(
            "=================================================="
        )

        # --------------------------------------------------------
        # Final callback
        # --------------------------------------------------------

        self._notify_progress(
            progress_callback=progress_callback,
            indexed=total_indexed,
            total=total_chunks,
            current_step=(
                "Repository indexing completed "
                f"({total_indexed}/{total_chunks} chunks)"
            ),
        )

        return total_indexed

    # ============================================================
    # Progress Callback
    # ============================================================

    @staticmethod
    def _notify_progress(
        *,
        progress_callback: IndexProgressCallback | None,
        indexed: int,
        total: int,
        current_step: str,
    ) -> None:
        """
        Notify the processing service about indexing progress.

        Progress callbacks must never break indexing itself.

        If the database progress update fails, indexing should
        continue.
        """

        if progress_callback is None:
            return

        try:
            progress_callback(
                indexed,
                total,
                current_step,
            )

        except Exception:
            logger.exception(
                "Indexing progress callback failed | "
                "indexed=%d total=%d",
                indexed,
                total,
            )

    # ============================================================
    # Embeddings
    # ============================================================

    def _generate_embeddings(
        self,
        chunks: list[CodeChunk],
        *,
        chunk_offset: int,
        total_chunks: int,
        progress_callback: IndexProgressCallback | None,
    ) -> list[list[float]]:
        """
        Generate embeddings for one controlled repository batch.

        EmbeddingService may internally process smaller batches.
        Forward that progress to the repository processing pipeline.
        """

        if not chunks:
            return []

        texts: list[str] = []

        for chunk in chunks:
            content = self._prepare_embedding_text(chunk)

            if not content:
                raise RuntimeError(
                    "Cannot generate embedding for an empty chunk | "
                    f"chunk_id={chunk.id}"
                )

            texts.append(content)

        logger.debug(
            "Sending %d texts to embedding service",
            len(texts),
        )

        def on_embedding_progress(
            processed: int,
            batch_total: int,
        ) -> None:
            """
            Convert embedding-service local progress into
            repository-global progress.
            """

            if progress_callback is None:
                return

            global_processed = min(
                chunk_offset + processed,
                total_chunks,
            )

            progress_callback(
                global_processed,
                total_chunks,
                (
                    "Generating embeddings "
                    f"({global_processed}/{total_chunks} chunks)"
                ),
            )

        try:
            embeddings = self.embedding_service.embed_documents(
                texts,
                progress_callback=on_embedding_progress,
            )

        except Exception:
            logger.exception(
                "Embedding generation failed | texts=%d",
                len(texts),
            )
            raise

        if embeddings is None:
            raise RuntimeError(
                "Embedding service returned None."
            )

        return embeddings

    # ============================================================
    # Embedding Text Preparation
    # ============================================================

    @staticmethod
    def _prepare_embedding_text(
        chunk: CodeChunk,
    ) -> str:
        """
        Prepare text sent to the embedding model.
        """

        content = (
            chunk.content
            if isinstance(
                chunk.content,
                str,
            )
            else str(
                chunk.content or ""
            )
        ).strip()

        if not content:
            return ""

        metadata = (
            chunk.metadata
            if isinstance(
                chunk.metadata,
                dict,
            )
            else {}
        )

        parts: list[str] = []

        parts.append(
            f"Repository ID: {chunk.repository_id}"
        )

        if chunk.file_path:
            parts.append(
                f"File: {chunk.file_path}"
            )

        if chunk.language:
            parts.append(
                f"Language: {chunk.language}"
            )

        if chunk.chunk_type:
            parts.append(
                f"Chunk Type: {chunk.chunk_type}"
            )

        if chunk.title:
            parts.append(
                f"Title: {chunk.title}"
            )

        module_name = metadata.get(
            "module_name"
        )

        class_name = metadata.get(
            "class_name"
        )

        function_name = metadata.get(
            "function_name"
        )

        if module_name:
            parts.append(
                f"Module: {module_name}"
            )

        if class_name:
            parts.append(
                f"Class: {class_name}"
            )

        if function_name:
            parts.append(
                f"Function: {function_name}"
            )

        parts.append(
            "Content:"
        )

        parts.append(
            content
        )

        return "\n".join(
            parts
        )

    # ============================================================
    # Point Builder
    # ============================================================

    def _build_points(
        self,
        *,
        chunks: list[CodeChunk],
        embeddings: list[list[float]],
        chunk_offset: int,
    ) -> list[dict]:
        """
        Build Qdrant points from chunks and embeddings.
        """

        if len(chunks) != len(embeddings):
            raise RuntimeError(
                "Cannot build Qdrant points because "
                "chunk and embedding counts differ."
            )

        points: list[dict] = []

        for index, (
            chunk,
            embedding,
        ) in enumerate(
            zip(
                chunks,
                embeddings,
            )
        ):

            if chunk.id is None:
                raise RuntimeError(
                    "Chunk id cannot be None."
                )

            if not embedding:
                raise RuntimeError(
                    "Empty embedding returned | "
                    f"chunk_id={chunk.id}"
                )

            points.append(
                {
                    "chunk_id": chunk.id,
                    "embedding": embedding,
                    "payload": self._build_payload(
                        chunk=chunk,
                        chunk_index=(
                            chunk_offset
                            + index
                        ),
                    ),
                }
            )

        return points

    # ============================================================
    # Payload Builder
    # ============================================================

    @staticmethod
    def _build_payload(
        *,
        chunk: CodeChunk,
        chunk_index: int,
    ) -> dict:
        """
        Build generic repository metadata for Qdrant.
        """

        metadata = (
            chunk.metadata
            if isinstance(
                chunk.metadata,
                dict,
            )
            else {}
        )

        file_path = str(
            chunk.file_path or ""
        )

        path = Path(
            file_path,
        )

        content = (
            chunk.content
            if isinstance(
                chunk.content,
                str,
            )
            else str(
                chunk.content or ""
            )
        )

        return {
            "source_type": "repository",

            "repository_id": str(
                chunk.repository_id,
            ),

            "chunk_id": str(
                chunk.id,
            ),

            "chunk_index": chunk_index,

            "chunk_type": chunk.chunk_type,

            "file_path": file_path,

            "filename": path.name,

            "extension": path.suffix.lower(),

            "language": chunk.language,

            "title": chunk.title,

            "text": content,

            "content_length": len(
                content,
            ),

            "metadata": metadata,

            "module_name": metadata.get(
                "module_name",
            ),

            "class_name": metadata.get(
                "class_name",
            ),

            "function_name": metadata.get(
                "function_name",
            ),

            "api_path": metadata.get(
                "api_path",
            ),

            "http_method": metadata.get(
                "http_method",
            ),

            "framework": metadata.get(
                "framework",
            ),

            "parser": metadata.get(
                "parser",
            ),

            "decorators": metadata.get(
                "decorators",
            ),

            "base_classes": metadata.get(
                "base_classes",
            ),

            "methods": metadata.get(
                "methods",
            ),

            "attributes": metadata.get(
                "attributes",
            ),

            "arguments": metadata.get(
                "arguments",
            ),

            "return_type": metadata.get(
                "return_type",
            ),

            "is_async": metadata.get(
                "is_async",
            ),

            "is_method": metadata.get(
                "is_method",
            ),

            "imports": metadata.get(
                "imports",
            ),

            "classes": metadata.get(
                "classes",
            ),

            "functions": metadata.get(
                "functions",
            ),

            "apis": metadata.get(
                "apis",
            ),
        }

    # ============================================================
    # Qdrant Upload
    # ============================================================

    def _upsert_points(
        self,
        points: list[dict],
    ) -> int:
        """
        Upload points to Qdrant in controlled batches.
        """

        if not points:
            return 0

        indexed = 0

        total_points = len(
            points,
        )

        for start in range(
            0,
            total_points,
            self.UPSERT_BATCH_SIZE,
        ):

            batch = points[
                start : start
                + self.UPSERT_BATCH_SIZE
            ]

            logger.info(
                "Uploading Qdrant batch | "
                "points=%d-%d/%d",
                start + 1,
                start + len(batch),
                total_points,
            )

            try:

                uploaded = (
                    self.qdrant_service.upsert_chunks(
                        batch,
                    )
                )

            except Exception:

                logger.exception(
                    "Qdrant upsert failed | "
                    "points=%d-%d",
                    start + 1,
                    start + len(batch),
                )

                raise

            if uploaded is None:
                uploaded = 0

            indexed += int(
                uploaded
            )

            logger.info(
                "Qdrant batch completed | "
                "uploaded=%d | "
                "total_uploaded=%d",
                uploaded,
                indexed,
            )

        return indexed