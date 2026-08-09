"""
Generic embedding service.

Provides shared model loading and batch/query embeddings.
"""

from __future__ import annotations

from threading import Lock
from typing import Sequence

from sentence_transformers import SentenceTransformer

from src.core.config import settings
from src.core.logging import get_logger


logger = get_logger(__name__)


class EmbeddingService:
    """Shared embedding provider for all knowledge modules."""

    _model: SentenceTransformer | None = None
    _lock = Lock()

    def __init__(self) -> None:
        self.model = self._get_model()

    @classmethod
    def _get_model(cls) -> SentenceTransformer:
        if cls._model is None:
            with cls._lock:
                if cls._model is None:
                    logger.info(
                        "Loading embedding model: %s",
                        settings.qdrant.EMBEDDING_MODEL,
                    )

                    cls._model = SentenceTransformer(
                        settings.qdrant.EMBEDDING_MODEL,
                        device=settings.qdrant.EMBEDDING_DEVICE,
                    )

        return cls._model

    def embed_text(self, text: str) -> list[float]:
        return self._encode(
            [self._validate(text)]
        )[0]

    def embed_documents(
        self,
        documents: Sequence[str],
    ) -> list[list[float]]:
        if not documents:
            return []

        texts = [
            self._validate(text)
            for text in documents
        ]

        return self._encode(texts)

    def embedding_dimension(self) -> int:
        dimension = self.model.get_sentence_embedding_dimension()

        if dimension is None:
            raise RuntimeError(
                "Embedding model did not provide a vector dimension."
            )

        return dimension

    def warmup(self) -> None:
        self.embed_text("warmup")

    def _encode(
        self,
        texts: Sequence[str],
    ) -> list[list[float]]:
        embeddings = self.model.encode(
            list(texts),
            normalize_embeddings=True,
            convert_to_numpy=True,
            batch_size=settings.qdrant.EMBEDDING_BATCH_SIZE,
            show_progress_bar=False,
        )

        return embeddings.tolist()

    @staticmethod
    def _validate(text: str) -> str:
        if not isinstance(text, str):
            raise TypeError("Text must be a string.")

        text = text.strip()

        if not text:
            raise ValueError("Text cannot be empty.")

        return text