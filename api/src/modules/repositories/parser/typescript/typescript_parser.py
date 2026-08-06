from __future__ import annotations

from pathlib import Path

from src.modules.repositories.parser.javascript.javascript_parser import (
    JavaScriptParser,
)
from src.modules.repositories.parser.models.parsed_module import (
    ParsedModule,
)


class TypeScriptParser(JavaScriptParser):
    """
    Generic TypeScript parser.

    Reuses the JavaScript parser since most syntax
    is compatible.

    Supports:
        - TypeScript (.ts)
        - React (.tsx)
        - Express
        - NestJS
        - Next.js
    """

    def parse(
        self,
        file_path: Path,
    ) -> ParsedModule:

        module = super().parse(file_path)

        if file_path.suffix.lower() == ".tsx":
            module.language = "TypeScript React"
        else:
            module.language = "TypeScript"

        module.metadata.update(
            {
                "parser": "TypeScriptParser",
                "extension": file_path.suffix.lower(),
            }
        )

        return module