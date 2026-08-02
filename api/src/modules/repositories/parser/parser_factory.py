from __future__ import annotations

from pathlib import Path

from src.core.logging import get_logger
from src.modules.repositories.parser.base_parser import (
    BaseParser,
)
from src.modules.repositories.parser.python.python_parser import (
    PythonParser,
)

logger = get_logger(__name__)


class ParserFactory:
    """
    Factory responsible for resolving parsers for repository files.

    Responsibilities
    ----------------
    - Register language parsers
    - Resolve parser by file extension
    - Support future languages
    """

    _PARSERS: dict[str, BaseParser] = {}

    _INITIALIZED = False

    @classmethod
    def initialize(cls) -> None:
        """
        Register built-in parsers.

        Safe to call multiple times.
        """

        if cls._INITIALIZED:
            return

        logger.info(
            "Initializing repository parsers."
        )

        # -----------------------------------------
        # Python
        # -----------------------------------------

        cls.register(
            parser=PythonParser(),
            extensions={
                ".py",
                ".pyi",
            },
        )

        # -----------------------------------------
        # Future languages
        # -----------------------------------------

        # cls.register(
        #     TypeScriptParser(),
        #     {".ts", ".tsx"},
        # )

        # cls.register(
        #     JavaParser(),
        #     {".java"},
        # )

        # cls.register(
        #     GoParser(),
        #     {".go"},
        # )

        # cls.register(
        #     CSharpParser(),
        #     {".cs"},
        # )

        cls._INITIALIZED = True

        logger.info(
            "Registered %d parser extensions.",
            len(cls._PARSERS),
        )

    @classmethod
    def get_parser(
        cls,
        file_path: Path,
    ) -> BaseParser | None:
        """
        Return parser for a file.
        """

        cls.initialize()

        extension = file_path.suffix.lower()

        parser = cls._PARSERS.get(extension)

        if parser is None:

            logger.debug(
                "No parser registered for extension: %s",
                extension,
            )

        return parser

    @classmethod
    def register(
        cls,
        *,
        parser: BaseParser,
        extensions: set[str],
    ) -> None:
        """
        Register parser for one or more extensions.
        """

        for extension in extensions:

            extension = extension.lower()

            if extension in cls._PARSERS:

                logger.warning(
                    "Replacing parser for extension %s",
                    extension,
                )

            cls._PARSERS[extension] = parser

    @classmethod
    def supported_extensions(
        cls,
    ) -> list[str]:
        """
        Return supported file extensions.
        """

        cls.initialize()

        return sorted(
            cls._PARSERS.keys()
        )

    @classmethod
    def clear(
        cls,
    ) -> None:
        """
        Clear parser registry.

        Mainly used for testing.
        """

        cls._PARSERS.clear()
        cls._INITIALIZED = False