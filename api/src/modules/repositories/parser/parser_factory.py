from __future__ import annotations

from pathlib import Path

from src.modules.repositories.parser.base_parser import (
    BaseParser,
)
from src.modules.repositories.parser.python.python_parser import (
    PythonParser,
)


class ParserFactory:
    """
    Factory responsible for resolving the appropriate parser
    for a source file.

    The factory is language-agnostic and can support any parser
    implementation by registering one or more file extensions.
    """

    _PARSERS: dict[str, BaseParser] = {}

    @classmethod
    def initialize(cls) -> None:
        """
        Register built-in parsers.
        Safe to call multiple times.
        """

        if cls._PARSERS:
            return

        cls.register(
            parser=PythonParser(),
            extensions={
                ".py",
                ".pyi",
            },
        )

    @classmethod
    def get_parser(
        cls,
        file_path: Path,
    ) -> BaseParser | None:

        cls.initialize()

        return cls._PARSERS.get(
            file_path.suffix.lower(),
        )

    @classmethod
    def register(
        cls,
        parser: BaseParser,
        extensions: set[str],
    ) -> None:
        """
        Register a parser for one or more file extensions.
        """

        for extension in extensions:

            cls._PARSERS[
                extension.lower()
            ] = parser
            