from __future__ import annotations

from threading import Lock
from time import perf_counter
from typing import Callable, Sequence

from sentence_transformers import SentenceTransformer

from src.core.config import settings
from src.core.logging import get_logger


logger = get_logger(__name__)


EmbeddingProgressCallback = Callable[
    [int, int],
    None,
]


class EmbeddingService:
    """
    Generic embedding service.

    Shared by:
        - Documents
        - Repositories
        - Chat/RAG
        - Google Drive
        - Future knowledge sources

    The service keeps the existing public API while allowing
    controlled batch processing and optional progress reporting.
    """

    _model: SentenceTransformer | None = None
    _lock = Lock()

    def __init__(self) -> None:
        self.model = self._get_model()

    # ============================================================
    # Model Loading
    # ============================================================

    @classmethod
    def _get_model(
        cls,
    ) -> SentenceTransformer:

        if cls._model is not None:
            return cls._model

        with cls._lock:

            if cls._model is not None:
                return cls._model

            model_name = (
                settings.qdrant.EMBEDDING_MODEL
            )

            device = (
                settings.qdrant.EMBEDDING_DEVICE
            )

            logger.info(
                "Loading embedding model | "
                "model=%s | device=%s",
                model_name,
                device,
            )

            started = perf_counter()

            try:

                cls._model = SentenceTransformer(
                    model_name,
                    device=device,
                )

            except Exception:

                logger.exception(
                    "Failed to load embedding model | "
                    "model=%s | device=%s",
                    model_name,
                    device,
                )

                raise

            duration = (
                perf_counter()
                - started
            )

            dimension = (
                cls._model
                .get_sentence_embedding_dimension()
            )

            logger.info(
                "Embedding model loaded | "
                "model=%s | "
                "device=%s | "
                "dimension=%s | "
                "duration=%.2fs",
                model_name,
                device,
                dimension,
                duration,
            )

        return cls._model

    # ============================================================
    # Single Text
    # ============================================================

    def embed_text(
        self,
        text: str,
    ) -> list[float]:

        validated_text = self._validate(
            text,
        )

        return self._encode(
            [validated_text],
        )[0]

    # ============================================================
    # Document Embeddings
    # ============================================================

    def embed_documents(
        self,
        documents: Sequence[str],
        progress_callback: EmbeddingProgressCallback | None = None,
    ) -> list[list[float]]:
        """
        Generate embeddings for multiple documents.

        Existing callers remain compatible:

            embed_documents(documents)

        Optional progress callback:

            callback(processed, total)
        """

        if not documents:
            return []

        texts = [
            self._validate(text)
            for text in documents
        ]

        total = len(texts)

        batch_size = int(
            settings.qdrant.EMBEDDING_BATCH_SIZE
        )

        if batch_size <= 0:
            raise ValueError(
                "EMBEDDING_BATCH_SIZE must be greater than zero."
            )

        logger.info(
            "Generating document embeddings | "
            "documents=%d | "
            "batch_size=%d | "
            "device=%s",
            total,
            batch_size,
            settings.qdrant.EMBEDDING_DEVICE,
        )

        all_embeddings: list[list[float]] = []

        started = perf_counter()

        for start in range(
            0,
            total,
            batch_size,
        ):

            end = min(
                start + batch_size,
                total,
            )

            batch = texts[
                start:end
            ]

            batch_number = (
                start // batch_size
            ) + 1

            total_batches = (
                total + batch_size - 1
            ) // batch_size

            logger.info(
                "Embedding mini-batch | "
                "batch=%d/%d | "
                "documents=%d-%d | "
                "size=%d",
                batch_number,
                total_batches,
                start + 1,
                end,
                len(batch),
            )

            batch_started = perf_counter()

            embeddings = self._encode(
                batch,
            )

            batch_duration = (
                perf_counter()
                - batch_started
            )

            if len(embeddings) != len(batch):
                raise RuntimeError(
                    "Embedding count does not match "
                    "batch count. "
                    f"expected={len(batch)} "
                    f"received={len(embeddings)}"
                )

            all_embeddings.extend(
                embeddings
            )

            processed = len(
                all_embeddings
            )

            logger.info(
                "Embedding mini-batch completed | "
                "batch=%d/%d | "
                "processed=%d/%d | "
                "duration=%.2fs",
                batch_number,
                total_batches,
                processed,
                total,
                batch_duration,
            )

            if progress_callback is not None:
                progress_callback(
                    processed,
                    total,
                )

        duration = (
            perf_counter()
            - started
        )

        logger.info(
            "Document embeddings generated | "
            "documents=%d | "
            "embeddings=%d | "
            "duration=%.2fs",
            total,
            len(all_embeddings),
            duration,
        )

        if len(all_embeddings) != total:
            raise RuntimeError(
                "Embedding count does not match "
                "document count. "
                f"documents={total} "
                f"embeddings={len(all_embeddings)}"
            )

        return all_embeddings

    # ============================================================
    # Dimension
    # ============================================================

    def embedding_dimension(
        self,
    ) -> int:

        dimension = (
            self.model
            .get_sentence_embedding_dimension()
        )

        if dimension is None:
            raise RuntimeError(
                "Embedding model did not provide "
                "a vector dimension."
            )

        return int(
            dimension,
        )

    # ============================================================
    # Warmup
    # ============================================================

    def warmup(
        self,
    ) -> None:

        logger.info(
            "Embedding model warmup started."
        )

        started = perf_counter()

        self.embed_text(
            "warmup",
        )

        logger.info(
            "Embedding model warmup completed | "
            "duration=%.2fs",
            perf_counter() - started,
        )

    # ============================================================
    # Internal Encoding
    # ============================================================

    def _encode(
        self,
        texts: Sequence[str],
    ) -> list[list[float]]:

        if not texts:
            return []

        batch_size = int(
            settings.qdrant.EMBEDDING_BATCH_SIZE
        )

        if batch_size <= 0:
            raise ValueError(
                "EMBEDDING_BATCH_SIZE must be greater than zero."
            )

        logger.debug(
            "SentenceTransformer encoding | "
            "texts=%d | "
            "batch_size=%d | "
            "device=%s",
            len(texts),
            batch_size,
            settings.qdrant.EMBEDDING_DEVICE,
        )

        started = perf_counter()

        try:

            embeddings = self.model.encode(
                list(texts),
                normalize_embeddings=True,
                convert_to_numpy=True,
                batch_size=batch_size,
                show_progress_bar=False,
            )

        except Exception:

            logger.exception(
                "SentenceTransformer encoding failed | "
                "texts=%d | "
                "batch_size=%d | "
                "device=%s",
                len(texts),
                batch_size,
                settings.qdrant.EMBEDDING_DEVICE,
            )

            raise

        duration = (
            perf_counter()
            - started
        )

        if embeddings is None:
            raise RuntimeError(
                "Embedding model returned no embeddings."
            )

        try:
            embedding_count = len(
                embeddings,
            )

        except TypeError as exc:

            raise RuntimeError(
                "Embedding model returned an invalid result."
            ) from exc

        if embedding_count != len(texts):
            raise RuntimeError(
                "Embedding count does not match input count. "
                f"inputs={len(texts)} "
                f"embeddings={embedding_count}"
            )

        logger.debug(
            "SentenceTransformer encoding completed | "
            "texts=%d | "
            "duration=%.2fs",
            len(texts),
            duration,
        )

        return embeddings.tolist()

    # ============================================================
    # Validation
    # ============================================================

    @staticmethod
    def _validate(
        text: str,
    ) -> str:

        if not isinstance(
            text,
            str,
        ):
            raise TypeError(
                "Text must be a string."
            )

        text = text.strip()

        if not text:
            raise ValueError(
                "Text cannot be empty."
            )

        return text