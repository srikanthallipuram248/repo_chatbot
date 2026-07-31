from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class ParsedClass:
    """
    Language-independent representation of a class, interface,
    struct, enum, or similar type declaration.
    """

    # Basic information
    name: str
    line: int

    # Inheritance
    base_classes: list[str] = field(
        default_factory=list,
    )

    # Language annotations
    decorators: list[str] = field(
        default_factory=list,
    )

    # Members
    methods: list[str] = field(
        default_factory=list,
    )

    attributes: list[str] = field(
        default_factory=list,
    )

    # Documentation
    docstring: str | None = None

    # Source
    source_code: str | None = None

    # Additional language-specific metadata
    metadata: dict[str, str] = field(
        default_factory=dict,
    )