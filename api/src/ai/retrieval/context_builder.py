from __future__ import annotations

from typing import Any


class ContextBuilder:
    """
    Build bounded, source-aware context for the LLM.

    Input:
        Ranked retrieval chunks.

    Output:
        - Grounded context
        - Source metadata
        - Retrieval statistics

    Designed for:
        documents
        repositories
        Google Drive
        databases
        images
        future knowledge sources
    """

    DEFAULT_MAX_CONTEXT_CHARS = 30_000

    def build(
        self,
        documents: list[dict[str, Any]],
        *,
        max_context_chars: int | None = None,
    ) -> dict[str, Any]:
        """
        Build bounded LLM context from ranked evidence.
        """

        if not documents:
            return self._empty()

        max_chars = max(
            1,
            max_context_chars
            or self.DEFAULT_MAX_CONTEXT_CHARS,
        )

        ranked = sorted(
            documents,
            key=self._score,
            reverse=True,
        )

        parts: list[str] = []
        sources: list[dict[str, Any]] = []

        seen_chunks: set[str] = set()
        current_size = 0

        for document in ranked:

            if self._is_duplicate(
                document,
                seen_chunks,
            ):
                continue

            text = self._text(
                document
            )

            if not text:
                continue

            block = self._format_block(
                document,
                text,
            )

            block_size = len(block)

            if (
                current_size + block_size
                > max_chars
            ):
                continue

            parts.append(block)

            current_size += block_size

            sources.append(
                self._source(
                    document
                )
            )

        return {
            "context": "\n\n".join(parts),
            "sources": sources,
            "statistics": {
                "chunks": len(parts),
                "sources": len(sources),
                "characters": current_size,
                "max_context_chars": max_chars,
            },
        }

    # =========================================================
    # Duplicate Detection
    # =========================================================

    @staticmethod
    def _is_duplicate(
        document: dict[str, Any],
        seen_chunks: set[str],
    ) -> bool:
        """
        Remove duplicate chunks while preserving ranking.
        """

        chunk_id = document.get(
            "chunk_id"
        )

        if chunk_id is None:
            return False

        key = str(chunk_id)

        if key in seen_chunks:
            return True

        seen_chunks.add(key)

        return False

    # =========================================================
    # Text
    # =========================================================

    @staticmethod
    def _text(
        document: dict[str, Any],
    ) -> str:
        """
        Resolve the actual evidence text.

        `text` is preferred because it is the canonical
        indexed chunk field.
        """

        text = (
            document.get("text")
            or document.get("content")
            or ""
        )

        if not isinstance(
            text,
            str,
        ):
            return ""

        return text.strip()

    # =========================================================
    # Score
    # =========================================================

    @staticmethod
    def _score(
        document: dict[str, Any],
    ) -> float:
        """
        Resolve ranking score.

        The reranker is the final ranking signal.
        """

        for field in (
            "reranker_score",
            "hybrid_score",
            "vector_score",
            "bm25_normalized",
            "rrf_score",
        ):
            value = document.get(
                field
            )

            if value is None:
                continue

            try:
                return float(value)

            except (
                TypeError,
                ValueError,
            ):
                continue

        return 0.0

    # =========================================================
    # Context Formatting
    # =========================================================

    @classmethod
    def _format_block(
        cls,
        document: dict[str, Any],
        text: str,
    ) -> str:
        """
        Format one evidence block for the LLM.

        Metadata is kept compact so most of the context
        budget remains available for actual document text.
        """

        metadata = dict(
            document.get(
                "metadata"
            )
            or {}
        )

        knowledge_type = (
            document.get(
                "knowledge_type"
            )
            or metadata.get(
                "source_type"
            )
            or "document"
        )

        filename = (
            document.get(
                "filename"
            )
            or document.get(
                "title"
            )
            or metadata.get(
                "filename"
            )
            or "Unknown"
        )

        lines = [
            f"Source Type: {knowledge_type}",
            f"File: {filename}",
        ]

        fields = (
            ("title", "Title"),
            ("page_number", "Page"),
            ("sheet_name", "Sheet"),
            ("row_start", "Row Start"),
            ("row_end", "Row End"),
            ("file_path", "Path"),
            ("line_start", "Line Start"),
            ("line_end", "Line End"),
        )

        for field, label in fields:

            value = document.get(
                field
            )

            if value is None:
                value = metadata.get(
                    field
                )

            if value is not None:
                lines.append(
                    f"{label}: {value}"
                )

        lines.append("")
        lines.append(text)

        return "\n".join(lines)

    # =========================================================
    # Source Metadata
    # =========================================================

    @classmethod
    def _source(
        cls,
        document: dict[str, Any],
    ) -> dict[str, Any]:

        metadata = dict(
            document.get(
                "metadata"
            )
            or {}
        )

        return {
            "document_id": document.get(
                "document_id"
            ),
            "chunk_id": document.get(
                "chunk_id"
            ),
            "chunk_index": document.get(
                "chunk_index"
            ),
            "filename": (
                document.get(
                    "filename"
                )
                or document.get(
                    "title"
                )
            ),
            "title": document.get(
                "title"
            ),
            "knowledge_type": document.get(
                "knowledge_type",
                "document",
            ),
            "page_number": document.get(
                "page_number"
            ),
            "repository_id": document.get(
                "repository_id"
            ),
            "drive_file_id": document.get(
                "drive_file_id"
            ),
            "file_type": document.get(
                "file_type"
            ),
            "extension": document.get(
                "extension"
            ),
            "score": cls._score(
                document
            ),
            "vector_score": document.get(
                "vector_score"
            ),
            "bm25_score": document.get(
                "bm25_score"
            ),
            "hybrid_score": document.get(
                "hybrid_score"
            ),
            "reranker_score": document.get(
                "reranker_score"
            ),
            "metadata": metadata,
        }

    # =========================================================
    # Empty
    # =========================================================

    @staticmethod
    def _empty() -> dict[str, Any]:
        return {
            "context": "",
            "sources": [],
            "statistics": {
                "chunks": 0,
                "sources": 0,
                "characters": 0,
                "max_context_chars": 0,
            },
        }