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

    Reuses JavaScriptParser because most TypeScript syntax
    is compatible with JavaScript.

    Supports:
        - TypeScript (.ts)
        - React TypeScript (.tsx)
        - Express
        - NestJS
        - Next.js

    The parser produces the same language-independent
    ParsedModule representation used by the repository
    analysis pipeline.
    """

    def parse(
        self,
        file_path: Path,
    ) -> ParsedModule:

        module = super().parse(
            file_path,
        )

        suffix = file_path.suffix.lower()

        if suffix == ".tsx":
            module.language = "typescript-react"
        else:
            module.language = "typescript"

        module.metadata.update(
            {
                "parser": "TypeScriptParser",
                "extension": suffix,
                "language": module.language,
            }
        )

        return module