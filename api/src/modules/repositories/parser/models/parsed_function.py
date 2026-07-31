from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class ParsedFunction:
    """
    Language-independent representation of a function or method.

    Supports Python, JavaScript, TypeScript, Java, Go, C#,
    Kotlin, Rust and other languages.
    """

    # Basic information
    name: str
    line: int

    # Parameters
    arguments: list[str] = field(
        default_factory=list,
    )

    # Language annotations
    decorators: list[str] = field(
        default_factory=list,
    )

    # Return information
    return_type: str | None = None

    # Function type
    is_async: bool = False
    is_method: bool = False

    # Documentation
    docstring: str |None = None

    # Source
    source_code: str | None = None

    # Language-specific metadata
    metadata: dict[str, str] = field(
        default_factory=dict,
    )