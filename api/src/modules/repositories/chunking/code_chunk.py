from __future__ import annotations

from dataclasses import dataclass, field
from uuid import UUID


@dataclass(slots=True)
class CodeChunk:
    """
    Repository code chunk.

    Represents a single searchable unit that will be embedded
    and indexed into the vector database.
    """

    # =====================================================
    # Identity
    # =====================================================

    id: UUID

    repository_id: UUID

    # =====================================================
    # Source Information
    # =====================================================

    file_path: str

    language: str

    # =====================================================
    # Chunk Information
    # =====================================================

    chunk_type: str
    title: str
    content: str

    # =====================================================
    # Metadata
    # =====================================================

    metadata: dict[str, object] = field(
        default_factory=dict,
    )
