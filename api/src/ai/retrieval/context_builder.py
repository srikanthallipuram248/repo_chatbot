from __future__ import annotations

import re
from typing import Any


class ContextBuilder:
    """
    Build LLM context from retrieved documents.

    Responsibilities
    ----------------
    - Clean retrieved text
    - Remove duplicate chunks
    - Enforce context size limits
    - Build source metadata
    """

    DEFAULT_MAX_CONTEXT_CHARS = 12_000
    MIN_CHUNK_LENGTH = 30

    def build(
        self,
        documents: list[dict[str, Any]],
        *,
        max_context_chars: int | None = None,
    ) -> dict[str, Any]:
        """
        Build LLM context and source metadata.
        """

        if not documents:
            return self._empty_result()

        max_chars = (
            max_context_chars
            or self.DEFAULT_MAX_CONTEXT_CHARS
        )

        context_parts: list[str] = []
        sources: list[dict[str, Any]] = []

        seen_chunks: set[str] = set()
        seen_documents: set[Any] = set()
        seen_texts: set[str] = set()

        current_size = 0

        for document in documents:

            cleaned_text = self._prepare_chunk(
                document=document,
                seen_chunks=seen_chunks,
                seen_texts=seen_texts,
            )

            if cleaned_text is None:
                continue

            if current_size + len(cleaned_text) > max_chars:
                break

            context_parts.append(cleaned_text)
            current_size += len(cleaned_text)

            source = self._build_source(
                document,
                seen_documents,
            )

            if source is not None:
                sources.append(source)

        return {
            "context": "\n\n".join(context_parts),
            "sources": sources,
        }

    def _prepare_chunk(
        self,
        *,
        document: dict[str, Any],
        seen_chunks: set[str],
        seen_texts: set[str],
    ) -> str | None:
        """
        Validate, clean and deduplicate a chunk.
        """

        chunk_id = document.get("chunk_id")

        if chunk_id in seen_chunks:
            return None

        seen_chunks.add(chunk_id)

        text = self._clean_text(
            document.get("text") or ""
        )

        if len(text) < self.MIN_CHUNK_LENGTH:
            return None

        if text in seen_texts:
            return None

        seen_texts.add(text)

        return text

    def _build_source(
        self,
        document: dict[str, Any],
        seen_documents: set[Any],
    ) -> dict[str, Any] | None:
            """
            Build source metadata.
            """

            document_id = document.get("document_id")
            repository_id = document.get("repository_id")

            # Prevent duplicate document sources.
            # For repository search, document_id is usually None,
            # so fall back to repository_id + filename.
            unique_key = (
                document_id
                if document_id is not None
                else (
                    str(repository_id),
                    document.get("filename"),
                )
            )

            if unique_key in seen_documents:
                return None

            seen_documents.add(unique_key)

            return {
                "document_id": document_id,

                "repository_id": (
                    str(document.get("repository_id"))
                    if document.get("repository_id")
                    else None
                ),

                "chunk_id": (
                    str(document.get("chunk_id"))
                    if document.get("chunk_id")
                    else None
                ),

                "filename": (
                    document.get("filename")
                    or document.get("title")
                ),

                "title": document.get("title"),

                "page_number": document.get("page_number"),

                "score": document.get(
                    "reranker_score",
                    document.get("hybrid_score"),
                ),

                "reranker_score": document.get("reranker_score"),

                "hybrid_score": document.get("hybrid_score"),

                "vector_score": document.get("vector_score"),

                "bm25_score": document.get("bm25_score"),

                "chunk_index": document.get("chunk_index"),
            }
    
    @staticmethod
    def _clean_text(
        text: str,
    ) -> str:
        """
        Normalize whitespace.
        """

        text = text.strip()

        text = re.sub(
            r"\r\n?",
            "\n",
            text,
        )

        text = re.sub(
            r"[ \t]+",
            " ",
            text,
        )

        text = re.sub(
            r"\n{3,}",
            "\n\n",
            text,
        )

        return text

    @staticmethod
    def _empty_result() -> dict[str, Any]:
        """
        Empty context response.
        """

        return {
            "context": "",
            "sources": [],
        }