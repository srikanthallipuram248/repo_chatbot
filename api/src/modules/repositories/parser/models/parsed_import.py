from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class ParsedImport:
    """
    Language-independent representation of an import statement.

    Language-specific information is stored in metadata.
    """

    module: str

    alias: str | None = None

    is_relative: bool = False

    metadata: dict[str, Any] = field(
        default_factory=dict,
    )