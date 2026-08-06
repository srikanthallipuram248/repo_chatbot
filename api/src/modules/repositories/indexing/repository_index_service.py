from __future__ import annotations

from pathlib import Path
from time import perf_counter

from src.core.logging import get_logger
from src.modules.repositories.chunking.code_chunk import CodeChunk

logger = get_logger(__name__)


class RepositoryIndexService:
    """
    Repository Index Service.

    Responsibilities
    ----------------
    - Generate embeddings
    - Build vector payloads
    - Build Qdrant points
    - Batch upload vectors
    """

    EMBEDDING_BATCH_SIZE = 128
    UPSERT_BATCH_SIZE = 500

    def __init__(
        self,
        embedding_service,
        qdrant_service,
    ) -> None:

        self.embedding_service = embedding_service
        self.qdrant_service = qdrant_service

    # =====================================================
    # Public API
    # =====================================================

    def index_chunks(
        self,
        chunks: list[CodeChunk],
    ) -> int:
        """
        Generate embeddings and index repository chunks.

        Returns
        -------
        int
            Number of indexed chunks.
        """

        if not chunks:
            logger.info("No repository chunks to index.")
            return 0

        started = perf_counter()

        logger.info(
            "Starting repository indexing | chunks=%d",
            len(chunks),
        )

        total_indexed = 0

        for start in range(
            0,
            len(chunks),
            self.EMBEDDING_BATCH_SIZE,
        ):

            batch = chunks[
                start : start + self.EMBEDDING_BATCH_SIZE
            ]

            logger.info(
                "Generating embeddings | batch=%d-%d",
                start + 1,
                start + len(batch),
            )

            print("\n========== START EMBEDDING ==========")

            embeddings = self._generate_embeddings(
                batch,
            )

            print("========== END EMBEDDING ==========\n")
            
            print("\n========== EMBEDDINGS ==========")
            print("Batch Size :", len(batch))
            print("Embeddings :", len(embeddings))
            print("================================\n")

            if len(embeddings) != len(batch):
                raise RuntimeError(
                    "Embedding count does not match chunk count."
                )

            points = self._build_points(
                chunks=batch,
                embeddings=embeddings,
                chunk_offset=start,
            )
            
            print("\n========== POINTS ==========")
            print("Points Built :", len(points))

            if points:
                print("Sample Payload:")
                print(points[0]["payload"])

            print("================================\n")

            print("\n========== START QDRANT ==========")

            indexed = self._upsert_points(
                points,
            )

            print("========== END QDRANT ==========")

            total_indexed += indexed
            
            print("\n========== INDEXING ==========")
            print("Indexed So Far :", total_indexed)
            print("================================\n")

        logger.info(
            (
                "Repository indexing completed | "
                "indexed=%d "
                "duration=%.2fs"
            ),
            total_indexed,
            perf_counter() - started,
        )

        return total_indexed

    # =====================================================
    # Embeddings
    # =====================================================

    def _generate_embeddings(
        self,
        chunks: list[CodeChunk],
    ) -> list[list[float]]:

        texts = [
            chunk.content
            for chunk in chunks
        ]

        return self.embedding_service.embed_documents(
            texts,
        )

    # =====================================================
    # Point Builder
    # =====================================================

    def _build_points(
        self,
        *,
        chunks: list[CodeChunk],
        embeddings: list[list[float]],
        chunk_offset: int,
    ) -> list[dict]:

        points: list[dict] = []

        for index, (chunk, embedding) in enumerate(
            zip(chunks, embeddings)
        ):

            if chunk.id is None:
                raise RuntimeError(
                    "Chunk id cannot be None."
                )

            points.append(
                {
                    "chunk_id": chunk.id,
                    "embedding": embedding,
                    "payload": self._build_payload(
                        chunk=chunk,
                        chunk_index=chunk_offset + index,
                    ),
                }
            )

        return points

    # =====================================================
    # Payload Builder
    # =====================================================

    @staticmethod
    def _build_payload(
        *,
        chunk: CodeChunk,
        chunk_index: int,
    ) -> dict:

        metadata = (
            chunk.metadata
            if isinstance(chunk.metadata, dict)
            else {}
        )
        
        print("\n========== PAYLOAD ==========")
        print("Repository ID :", chunk.repository_id)
        print("Chunk ID      :", chunk.id)
        print("File          :", chunk.file_path)
        print("Knowledge     : repository")
        print("================================\n")

        return {
            # =====================================================
            # Repository
            # =====================================================

            "source_type": "repository",

            "repository_id": str(
                chunk.repository_id,
            ),

            "chunk_id": str(
                chunk.id,
            ),

            "chunk_index": chunk_index,

            "chunk_type": chunk.chunk_type,

            # =====================================================
            # File
            # =====================================================

            "file_path": chunk.file_path,

            "filename": Path(
                chunk.file_path,
            ).name,

            "extension": Path(
                chunk.file_path,
            ).suffix.lower(),

            "language": chunk.language,

            # =====================================================
            # Search
            # =====================================================

            "title": chunk.title,

            "text": chunk.content,

            "content_length": len(
                chunk.content,
            ),

            # =====================================================
            # Metadata
            # =====================================================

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

    # =====================================================
    # Qdrant Upload
    # =====================================================

    def _upsert_points(
        self,
        points: list[dict],
    ) -> int:

        indexed = 0

        for start in range(
            0,
            len(points),
            self.UPSERT_BATCH_SIZE,
        ):

            batch = points[
                start : start + self.UPSERT_BATCH_SIZE
            ]

            logger.info(
                "Uploading %d vectors to Qdrant.",
                len(batch),
            )

            indexed += (
                self.qdrant_service.upsert_chunks(
                    batch,
                )
            )

        return indexed