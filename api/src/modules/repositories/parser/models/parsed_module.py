from __future__ import annotations

from dataclasses import dataclass, field

from src.modules.repositories.parser.models.parsed_api import (
    ParsedAPI,
)
from src.modules.repositories.parser.models.parsed_class import (
    ParsedClass,
)
from src.modules.repositories.parser.models.parsed_function import (
    ParsedFunction,
)
from src.modules.repositories.parser.models.parsed_import import (
    ParsedImport,
)


@dataclass(slots=True)
class ParsedModule:
    """
    Language-independent representation of a parsed source file.

    Every language parser (Python, TypeScript, Java, Go, etc.)
    must produce this model.
    """

    # File metadata
    file_path: str = ""
    module_name: str = ""
    language: str = ""

    # Source information
    docstring: str | None = None
    source_code: str | None = None

    # Parsed elements
    imports: list[ParsedImport] = field(
        default_factory=list,
    )

    classes: list[ParsedClass] = field(
        default_factory=list,
    )

    functions: list[ParsedFunction] = field(
        default_factory=list,
    )

    apis: list[ParsedAPI] = field(
        default_factory=list,
    )

    # Optional metadata
    metadata: dict[str, str] = field(
        default_factory=dict,
    )