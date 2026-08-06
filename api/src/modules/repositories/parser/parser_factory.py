from __future__ import annotations

from pathlib import Path

from src.core.logging import get_logger
from src.modules.repositories.parser.base_parser import (
    BaseParser,
)
from src.modules.repositories.parser.javascript.javascript_parser import (
    JavaScriptParser,
)
from src.modules.repositories.parser.python.python_parser import (
    PythonParser,
)
from src.modules.repositories.parser.typescript.typescript_parser import (
    TypeScriptParser,
)

from src.modules.repositories.parser.php.php_parser import (
    PHPParser,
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

    # -----------------------------------------------------
    # Singleton Parser Instances
    # -----------------------------------------------------

    PYTHON_PARSER = PythonParser()

    JAVASCRIPT_PARSER = JavaScriptParser()

    TYPESCRIPT_PARSER = TypeScriptParser()

    # -----------------------------------------------------
    # Initialize
    # -----------------------------------------------------

    @classmethod
    def initialize(cls) -> None:
        """
        Register all supported language parsers.

        Safe to call multiple times.
        """

        if cls._INITIALIZED:
            return

        logger.info(
            "Initializing repository parsers...",
        )

        # -----------------------------------------
        # Python
        # -----------------------------------------

        cls.register(
            parser=cls.PYTHON_PARSER,
            extensions={
                ".py",
                ".pyi",
            },
        )

        # -----------------------------------------
        # JavaScript
        # -----------------------------------------

        cls.register(
            parser=cls.JAVASCRIPT_PARSER,
            extensions={
                ".js",
                ".jsx",
                ".mjs",
                ".cjs",
            },
        )

        # -----------------------------------------
        # TypeScript
        # -----------------------------------------

        cls.register(
            parser=cls.TYPESCRIPT_PARSER,
            extensions={
                ".ts",
                ".tsx",
            },
        )

        # -----------------------------------------
        # PHP
        # -----------------------------------------

        cls.register(
            parser=PHPParser(),
            extensions={
                ".php",
            },
        )


        # -----------------------------------------
        # Future Languages
        # -----------------------------------------
        #
        # JavaParser
        # GoParser
        # CSharpParser
        # PhpParser
        # KotlinParser
        # RustParser
        #

        cls._INITIALIZED = True

        logger.info(
            "Registered %d parser extensions.",
            len(cls._PARSERS),
        )

        logger.info(
            "Supported extensions: %s",
            ", ".join(cls.supported_extensions()),
        )

    # -----------------------------------------------------
    # Get Parser
    # -----------------------------------------------------

    @classmethod
    def get_parser(
        cls,
        file_path: Path,
    ) -> BaseParser | None:
        """
        Resolve parser by file extension.
        """

        cls.initialize()

        extension = file_path.suffix.lower()

        parser = cls._PARSERS.get(
            extension,
        )

        if parser is None:

            logger.debug(
                "No parser registered for extension: %s",
                extension,
            )

        return parser

    # -----------------------------------------------------
    # Register Parser
    # -----------------------------------------------------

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

            cls._PARSERS[
                extension
            ] = parser

    # -----------------------------------------------------
    # Supported Extensions
    # -----------------------------------------------------

    @classmethod
    def supported_extensions(
        cls,
    ) -> list[str]:
        """
        Return all supported extensions.
        """

        cls.initialize()

        return sorted(
            cls._PARSERS.keys(),
        )

    # -----------------------------------------------------
    # Reset Registry
    # -----------------------------------------------------

    @classmethod
    def clear(
        cls,
    ) -> None:
        """
        Clear parser registry.

        Mainly used in tests.
        """

        cls._PARSERS.clear()

        cls._INITIALIZED = False