from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

from src.modules.repositories.parser.models.parsed_module import (
    ParsedModule,
)


class BaseParser(ABC):
    """
    Base class for all language parsers.

    Every parser is responsible for converting a source file into a
    language-independent ParsedModule representation.

    Examples:
        PythonParser
        TypeScriptParser
        JavaParser
        GoParser
        CSharpParser
    """

    @abstractmethod
    def parse(
        self,
        file_path: Path,
    ) -> ParsedModule | None:
        """
        Parse a source file.

        Args:
            file_path:
                Absolute path to the source file.

        Returns:
            ParsedModule if parsing succeeds,
            otherwise None.
        """
        ...