from __future__ import annotations

from threading import Lock
from typing import Sequence

from sentence_transformers import SentenceTransformer

from src.core.config import settings
from src.core.logging import get_logger

logger = get_logger(__name__)


class EmbeddingService:
    """
    Enterprise Embedding Service.

    Responsibilities
    ----------------
    - Load the embedding model once per application.
    - Generate query embeddings.
    - Generate document embeddings.
    - Support batch embedding generation.
    - Support CPU/GPU execution.
    """

    _model: SentenceTransformer | None = None
    _model_lock = Lock()

    def __init__(self) -> None:
        """
        Initialize the shared embedding model.
        """

        if self.__class__._model is None:

            with self.__class__._model_lock:

                if self.__class__._model is None:

                    logger.info(
                        "Loading embedding model: %s",
                        settings.qdrant.EMBEDDING_MODEL,
                    )

                    self.__class__._model = SentenceTransformer(
                        model_name_or_path=settings.qdrant.EMBEDDING_MODEL,
                        device=settings.qdrant.EMBEDDING_DEVICE,
                    )

                    logger.info(
                        "Embedding model loaded successfully."
                    )

        self.model = self.__class__._model

        if self.model is None:
            raise RuntimeError(
                "Embedding model failed to initialize."
            )

    # =====================================================
    # Public API
    # =====================================================

    def embed_text(
        self,
        text: str,
    ) -> list[float]:
        """
        Generate an embedding for a single text.
        """

        cleaned_text = self._validate_text(text)

        return self._encode_single(cleaned_text)

    def embed_documents(
        self,
        documents: Sequence[str],
    ) -> list[list[float]]:
        """
        Generate embeddings for multiple documents.
        """

        if not documents:
            return []

        cleaned_documents = [
            self._validate_text(document)
            for document in documents
        ]

        return self._encode_batch(cleaned_documents)

    def embedding_dimension(self) -> int:
        """
        Return the embedding vector dimension.
        """

        return self.model.get_sentence_embedding_dimension()

    def warmup(self) -> None:
        """
        Warm the embedding model.

        Optional startup optimization that reduces the
        latency of the first real embedding request.
        """

        self.embed_text("warmup")

    # =====================================================
    # Private Helpers
    # =====================================================

    @staticmethod
    def _validate_text(
        text: str,
    ) -> str:
        """
        Validate and normalize input text.
        """

        if not isinstance(text, str):
            raise TypeError(
                "Text must be a string."
            )

        text = text.strip()

        if not text:
            raise ValueError(
                "Text cannot be empty."
            )

        return text

    def _encode_single(
        self,
        text: str,
    ) -> list[float]:
        """
        Encode a single text.
        """

        embedding = self.model.encode(
            text,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False,
        )

        return embedding.tolist()

    def _encode_batch(
        self,
        texts: Sequence[str],
    ) -> list[list[float]]:

        logger.info("Embedding started")
        logger.info("Documents: %d", len(texts))

        embeddings = self.model.encode(
            list(texts),
            normalize_embeddings=True,
            convert_to_numpy=True,
            batch_size=settings.qdrant.EMBEDDING_BATCH_SIZE,
            show_progress_bar=True,
        )

        logger.info("Embedding finished")
        logger.info("Vectors: %d", len(embeddings))

        return embeddings.tolist()
    
    