"""
Generic text chunking service.

Responsibilities:
- Split text into overlapping chunks
- Preserve chunk order
- Preserve optional source metadata
- Estimate token count
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from src.core.config import settings


@dataclass(slots=True)
class TextChunk:
    """A searchable chunk of source content."""

    chunk_index: int
    text: str
    token_count: int
    metadata: dict[str, Any] = field(
        default_factory=dict
    )

    @property
    def page_number(self) -> int | None:
        return self.metadata.get("page_number")

    @property
    def sheet_name(self) -> str | None:
        return self.metadata.get("sheet_name")

    @property
    def row_start(self) -> int | None:
        return self.metadata.get("row_start")

    @property
    def row_end(self) -> int | None:
        return self.metadata.get("row_end")


class ChunkingService:
    """Generic, reusable text chunker."""

    def __init__(self) -> None:
        self.chunk_size = getattr(
            settings.ai,
            "CHUNK_SIZE",
            350,
        )
        self.chunk_overlap = getattr(
            settings.ai,
            "CHUNK_OVERLAP",
            70,
        )

        self._validate_configuration()

    def chunk(
        self,
        *,
        text: str,
        metadata: dict[str, Any] | None = None,
    ) -> list[TextChunk]:

        text = self._validate_text(text)

        if not text:
            return []

        words = text.split()

        if not words:
            return []

        metadata = metadata or {}

        chunks: list[TextChunk] = []
        start = 0

        while start < len(words):
            end = min(
                start + self.chunk_size,
                len(words),
            )

            chunk_text = " ".join(
                words[start:end]
            )

            chunks.append(
                TextChunk(
                    chunk_index=len(chunks),
                    text=chunk_text,
                    token_count=self._estimate_tokens(
                        chunk_text
                    ),
                    metadata=dict(metadata),
                )
            )

            if end >= len(words):
                break

            start = end - self.chunk_overlap

        return chunks

    def _validate_configuration(self) -> None:
        if self.chunk_size <= 0:
            raise ValueError(
                "CHUNK_SIZE must be greater than 0."
            )

        if not 0 <= self.chunk_overlap < self.chunk_size:
            raise ValueError(
                "CHUNK_OVERLAP must be >= 0 and smaller than CHUNK_SIZE."
            )

    @staticmethod
    def _validate_text(text: str) -> str:
        if not isinstance(text, str):
            raise TypeError("Text must be a string.")

        return text.strip()

    @staticmethod
    def _estimate_tokens(text: str) -> int:
        return max(1, len(text.split()))