"""
Enterprise Cross Encoder Reranker
"""

from __future__ import annotations

import logging
import time
from typing import Any

import torch
from sentence_transformers import CrossEncoder

from src.ai.rerankers.base_reranker import BaseReranker

logger = logging.getLogger(__name__)


class CrossEncoderReranker(BaseReranker):
    """
    Enterprise Cross Encoder Reranker

    Model:
        BAAI/bge-reranker-v2-m3

    Features
    --------
    - Lazy loading
    - CPU/GPU support
    - Batch inference
    - Enterprise logging
    - Graceful handling of empty chunks
    """

    MODEL_NAME = "BAAI/bge-reranker-v2-m3"

    def __init__(self) -> None:

        self.device = (
            "cuda"
            if torch.cuda.is_available()
            else "cpu"
        )

        logger.info(
            "Loading Cross Encoder (%s) on %s",
            self.MODEL_NAME,
            self.device,
        )

        self.model = CrossEncoder(
            self.MODEL_NAME,
            device=self.device,
            trust_remote_code=True,
        )

        logger.info(
            "Cross Encoder loaded successfully."
        )

    def rerank(
        self,
        *,
        query: str,
        documents: list[dict[str, Any]],
        top_k: int,
    ) -> list[dict[str, Any]]:

        if not documents:
            return []

        started = time.perf_counter()

        valid_documents: list[dict[str, Any]] = []
        pairs: list[tuple[str, str]] = []

        for doc in documents:

            filename = doc.get("filename") or ""

            title = doc.get("title") or ""

            content = (
                doc.get("text")
                or doc.get("content")
                or ""
            )

            text = (
                f"Filename: {filename}\n"
                f"Title: {title}\n\n"
                f"{content}"
            ).strip()

            if not text:
                continue

            valid_documents.append(doc)
            pairs.append(
                (
                    query,
                    text,
                )
            )

        if not pairs:
            logger.warning(
                "No valid document text available for reranking."
            )
            return []

        logger.info("=" * 80)
        logger.info(
            "Cross Encoder Input Documents: %d",
            len(pairs),
        )

        for index, (_, text) in enumerate(
            pairs[:5],
            start=1,
        ):
            logger.info(
                "[%d] chars=%d preview=%s",
                index,
                len(text),
                text[:150].replace("\n", " "),
            )

        logger.info("=" * 80)

        scores = self.model.predict(
            pairs,
            batch_size=16,
            show_progress_bar=False,
        )

        ranked_documents: list[dict[str, Any]] = []

        for doc, score in zip(
            valid_documents,
            scores,
        ):

            item = doc.copy()

            item["reranker_score"] = float(score)

            ranked_documents.append(item)

        ranked_documents.sort(
            key=lambda d: d["reranker_score"],
            reverse=True,
        )

        elapsed_ms = (
            time.perf_counter() - started
        ) * 1000

        logger.info(
            "CrossEncoder reranked %d documents in %.2f ms",
            len(ranked_documents),
            elapsed_ms,
        )

        logger.info("=" * 80)

        for index, doc in enumerate(
            ranked_documents[:top_k],
            start=1,
        ):
            logger.info(
                "[%d] score=%.6f hybrid=%.6f title=%s",
                index,
                doc.get("reranker_score", 0.0),
                doc.get("hybrid_score", 0.0),
                doc.get("title")
                or doc.get("filename"),
            )

        logger.info("=" * 80)

        return ranked_documents[:top_k]