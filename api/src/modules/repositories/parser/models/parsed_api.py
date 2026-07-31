from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class ParsedAPI:
    """
    Language-independent representation of an API endpoint.

    Examples:
        FastAPI
        Flask
        Django
        Express.js
        NestJS
        Spring Boot
        ASP.NET
        Gin
        Fiber
        Echo
    """

    # HTTP information
    method: str
    path: str

    # Handler
    function_name: str

    # Source location
    line: int

    # Source code
    source_code: str | None = None

    # Additional framework-specific information
    metadata: dict[str, str] = field(
        default_factory=dict,
    )