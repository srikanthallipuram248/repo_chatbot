from __future__ import annotations

import ast
from pathlib import Path

from src.modules.repositories.parser.base_parser import (
    BaseParser,
)
from src.modules.repositories.parser.models.parsed_module import (
    ParsedModule,
)
from src.modules.repositories.parser.python.class_parser import (
    ClassParser,
)
from src.modules.repositories.parser.python.fastapi_parser import (
    FastAPIParser,
)
from src.modules.repositories.parser.python.function_parser import (
    FunctionParser,
)
from src.modules.repositories.parser.python.import_parser import (
    ImportParser,
)


class PythonParser(BaseParser):
    """
    Python source code parser.

    Converts a Python file into the language-independent
    ParsedModule representation.
    """

    def __init__(
        self,
        class_parser: ClassParser | None = None,
        function_parser: FunctionParser | None = None,
        import_parser: ImportParser | None = None,
        api_parser: FastAPIParser | None = None,
    ) -> None:

        self._class_parser = class_parser or ClassParser()
        self._function_parser = function_parser or FunctionParser()
        self._import_parser = import_parser or ImportParser()
        self._api_parser = api_parser or FastAPIParser()

    def parse(
        self,
        file_path: Path,
    ) -> ParsedModule:

        source = file_path.read_text(
            encoding="utf-8",
            errors="ignore",
        )

        tree = ast.parse(
            source,
            filename=str(file_path),
        )

        return ParsedModule(
            file_path=str(file_path),
            module_name=file_path.stem,
            language="Python",
            source_code=source,
            imports=self._import_parser.parse(
                tree,
            ),
            classes=self._class_parser.parse(
                tree,
                source,
            ),
            functions=self._function_parser.parse(
                tree,
                source,
            ),
            apis=self._api_parser.parse(
                tree,
                source,
            ),
        )