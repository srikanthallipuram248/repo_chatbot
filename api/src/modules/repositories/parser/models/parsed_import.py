from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class ParsedImport:
    """
    Language-independent representation of an import statement.

    Examples:
        Python:
            import os
            import numpy as np
            from app.services import UserService

        Java:
            import java.util.List;

        TypeScript:
            import React from "react";

        Go:
            import "fmt"

        C#:
            using System.Collections.Generic;
    """

    # Imported module/package
    module: str

    # Alias (if any)
    alias: str | None = None

    # Relative import
    is_relative: bool = False

    # Language-specific metadata
    metadata: dict[str, str] = field(
        default_factory=dict,
    )