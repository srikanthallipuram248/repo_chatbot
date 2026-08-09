from __future__ import annotations

import logging
import time
from threading import Lock
from typing import Any

import torch
from sentence_transformers import CrossEncoder

from src.ai.rerankers.base_reranker import BaseReranker
from src.core.config import settings


logger = logging.getLogger(__name__)


class CrossEncoderReranker(BaseReranker):
    """
    Generic Cross-Encoder reranker.

    Pipeline:

        Hybrid Candidates
              ↓
        Cross Encoder
              ↓
        Reranker Score
              ↓
        Top-K

    The original retrieval metadata is preserved.
    """

    DEFAULT_MODEL = "BAAI/bge-reranker-v2-m3"
    DEFAULT_BATCH_SIZE = 16
    DEFAULT_MAX_LENGTH = 512

    _model: CrossEncoder | None = None
    _lock = Lock()

    def __init__(self) -> None:

        self.model_name = getattr(
            settings.ai,
            "RERANKER_MODEL",
            self.DEFAULT_MODEL,
        )

        self.batch_size = getattr(
            settings.ai,
            "RERANKER_BATCH_SIZE",
            self.DEFAULT_BATCH_SIZE,
        )

        self.max_length = getattr(
            settings.ai,
            "RERANKER_MAX_LENGTH",
            self.DEFAULT_MAX_LENGTH,
        )

        configured_device = getattr(
            settings.ai,
            "RERANKER_DEVICE",
            None,
        )

        self.device = (
            configured_device
            or (
                "cuda"
                if torch.cuda.is_available()
                else "cpu"
            )
        )

        self._ensure_model()

    # =========================================================
    # Model
    # =========================================================

    def _ensure_model(self) -> None:
        """
        Load the shared CrossEncoder exactly once.
        """

        if self.__class__._model is not None:
            return

        with self.__class__._lock:

            if self.__class__._model is not None:
                return

            logger.info(
                "Loading reranker model=%s device=%s",
                self.model_name,
                self.device,
            )

            self.__class__._model = CrossEncoder(
                self.model_name,
                device=self.device,
                trust_remote_code=True,
                max_length=self.max_length,
            )

            logger.info(
                "Reranker model loaded successfully."
            )

    @property
    def model(self) -> CrossEncoder:
        model = self.__class__._model

        if model is None:
            raise RuntimeError(
                "Reranker model is not initialized."
            )

        return model

    # =========================================================
    # Public API
    # =========================================================

    def rerank(
        self,
        *,
        query: str,
        documents: list[dict[str, Any]],
        top_k: int,
    ) -> list[dict[str, Any]]:
        """
        Rerank documents against the query.
        """

        query = (query or "").strip()

        if (
            not query
            or not documents
            or top_k <= 0
        ):
            return []

        candidates = self._prepare_documents(
            documents
        )

        if not candidates:
            return []

        pairs = [
            (
                query,
                self._build_reranker_text(
                    document
                ),
            )
            for document in candidates
        ]

        started = time.perf_counter()

        scores = self.model.predict(
            pairs,
            batch_size=self.batch_size,
            show_progress_bar=False,
        )

        results = [
            self._with_score(
                document=document,
                score=score,
            )
            for document, score
            in zip(
                candidates,
                scores,
            )
        ]

        results.sort(
            key=lambda item: item[
                "reranker_score"
            ],
            reverse=True,
        )

        elapsed_ms = (
            time.perf_counter()
            - started
        ) * 1000

        logger.info(
            "Reranking completed | "
            "model=%s candidates=%d top_k=%d latency_ms=%.2f",
            self.model_name,
            len(candidates),
            top_k,
            elapsed_ms,
        )

        return results[:top_k]

    # =========================================================
    # Candidate Preparation
    # =========================================================

    @staticmethod
    def _prepare_documents(
        documents: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        """
        Keep only candidates containing usable text.
        """

        result: list[dict[str, Any]] = []

        for document in documents:

            text = (
                document.get("text")
                or document.get("content")
                or ""
            )

            if not isinstance(
                text,
                str,
            ):
                continue

            if not text.strip():
                continue

            item = document.copy()

            item["text"] = text.strip()

            result.append(item)

        return result

    # =========================================================
    # Reranker Input
    # =========================================================

    @staticmethod
    def _build_reranker_text(
        document: dict[str, Any],
    ) -> str:
        """
        Build compact semantic input.

        Content is prioritized over metadata.
        """

        filename = (
            document.get("filename")
            or ""
        )

        title = (
            document.get("title")
            or ""
        )

        text = (
            document.get("text")
            or document.get("content")
            or ""
        )

        parts = []

        if title:
            parts.append(
                f"Title: {title}"
            )

        if filename:
            parts.append(
                f"File: {filename}"
            )

        parts.append(text)

        return "\n".join(parts).strip()

    # =========================================================
    # Score
    # =========================================================

    @staticmethod
    def _with_score(
        *,
        document: dict[str, Any],
        score: Any,
    ) -> dict[str, Any]:
        """
        Preserve original document metadata and add
        normalized reranker information.
        """

        try:
            raw_score = float(score)

        except (
            TypeError,
            ValueError,
        ):
            raw_score = 0.0

        result = document.copy()

        result["reranker_score"] = raw_score

        # Sigmoid gives a convenient 0..1 diagnostic score.
        result["reranker_score_normalized"] = (
            1.0
            / (
                1.0
                + torch.exp(
                    torch.tensor(
                        -raw_score
                    )
                ).item()
            )
        )

        return result

    # =========================================================
    # Warmup
    # =========================================================

    def warmup(self) -> None:
        """
        Warm the model during application startup if desired.
        """

        self.rerank(
            query="warmup",
            documents=[
                {
                    "text": "warmup",
                }
            ],
            top_k=1,
        )