from __future__ import annotations

from pathlib import Path

from src.core.logging import get_logger
from src.modules.repositories.chunking.code_chunk import CodeChunk

logger = get_logger(__name__)


class RepositoryIndexService:
    """
    Repository Index Service.

    Responsibilities
    ----------------
    - Generate embeddings for repository chunks.
    - Build Qdrant payloads.
    - Build vector points.
    - Upsert vectors into Qdrant.
    """

    def __init__(
        self,
        embedding_service,
        qdrant_service,
    ) -> None:
        self.embedding_service = embedding_service
        self.qdrant_service = qdrant_service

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
            logger.info("No chunks to index.")
            return 0

        logger.info(
            "Indexing %d repository chunks.",
            len(chunks),
        )

        embeddings = self._generate_embeddings(
            chunks,
        )

        points = self._build_points(
            chunks=chunks,
            embeddings=embeddings,
        )

        indexed = self._upsert_points(
            points,
        )

        logger.info(
            "Successfully indexed %d chunks.",
            indexed,
        )

        return indexed

    # =====================================================
    # Embeddings
    # =====================================================

    def _generate_embeddings(
        self,
        chunks: list[CodeChunk],
    ) -> list[list[float]]:
        """
        Generate embeddings for repository chunks.
        """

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
    ) -> list[dict]:
        """
        Build Qdrant points.
        """

        points: list[dict] = []

        for index, (chunk, embedding) in enumerate(
            zip(chunks, embeddings)
        ):
            points.append(
                {
                    "chunk_id": chunk.id,
                    "embedding": embedding,
                    "payload": self._build_payload(
                        chunk=chunk,
                        chunk_index=index,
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
        """
        Build Qdrant payload.
        """

        payload = {
            "source_type": "repository",

            "repository_id": str(chunk.repository_id),

            "chunk_id": str(chunk.id),
            "chunk_index": chunk_index,
            "chunk_type": chunk.chunk_type,

            "file_path": chunk.file_path,
            "filename": Path(chunk.file_path).name,

            "language": chunk.language,

            "title": chunk.title,

            "text": chunk.content,
            "content": chunk.content,

            "metadata": chunk.metadata,
        }

        if isinstance(
            chunk.metadata,
            dict,
        ):
            payload.update(
                {
                    "class_name": chunk.metadata.get(
                        "class_name"
                    ),
                    "function_name": chunk.metadata.get(
                        "function_name"
                    ),
                    "api_path": chunk.metadata.get(
                        "api_path"
                    ),
                    "http_method": chunk.metadata.get(
                        "http_method"
                    ),
                }
            )

        return payload

    # =====================================================
    # Vector Store
    # =====================================================

    def _upsert_points(
        self,
        points: list[dict],
    ) -> int:
        """
        Upsert vectors into Qdrant.
        """

        return self.qdrant_service.upsert_chunks(
            points,
        )