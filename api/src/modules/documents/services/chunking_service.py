"""
Enterprise Chunking Service

Responsibilities
----------------
- Split text into overlapping chunks
- Preserve chunk order
- Estimate token count
"""

from __future__ import annotations

from dataclasses import dataclass

from src.core.config import settings


@dataclass(slots=True)
class TextChunk:
    """
    Represents a single text chunk.
    """

    chunk_index: int
    text: str
    token_count: int
    page_number: int | None = None


class ChunkingService:
    """
    Enterprise text chunking service.

    Chunks are created using words rather than characters
    to avoid breaking words in the middle.
    """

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

    # =====================================================
    # Public API
    # =====================================================

    def chunk(
        self,
        *,
        text: str,
    ) -> list[TextChunk]:
        """
        Split text into overlapping chunks.
        """

        text = self._validate_text(text)

        if not text:
            return []

        words = text.split()

        if not words:
            return []

        return self._build_chunks(words)

    # =====================================================
    # Chunk Builder
    # =====================================================

    def _build_chunks(
        self,
        words: list[str],
    ) -> list[TextChunk]:
        """
        Build overlapping text chunks.
        """

        chunks: list[TextChunk] = []

        start = 0
        chunk_index = 0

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
                    chunk_index=chunk_index,
                    text=chunk_text,
                    token_count=self._estimate_tokens(
                        chunk_text
                    ),
                    page_number=None,
                )
            )

            chunk_index += 1

            if end >= len(words):
                break

            start = end - self.chunk_overlap

        return chunks

    # =====================================================
    # Validation
    # =====================================================

    def _validate_configuration(
        self,
    ) -> None:
        """
        Validate chunking configuration.
        """

        if self.chunk_size <= 0:
            raise ValueError(
                "CHUNK_SIZE must be greater than 0."
            )

        if self.chunk_overlap < 0:
            raise ValueError(
                "CHUNK_OVERLAP cannot be negative."
            )

        if self.chunk_overlap >= self.chunk_size:
            raise ValueError(
                "CHUNK_OVERLAP must be smaller than CHUNK_SIZE."
            )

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

        return text.strip()

    # =====================================================
    # Utilities
    # =====================================================

    @staticmethod
    def _estimate_tokens(
        text: str,
    ) -> int:
        """
        Approximate token count.

        Used only for metadata and budgeting.
        """

        return max(
            1,
            len(text.split()),
        )
    