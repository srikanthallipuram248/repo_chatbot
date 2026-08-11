from __future__ import annotations

from pathlib import Path

from src.core.logging import get_logger
from src.modules.repositories.parser.base_parser import (
    BaseParser,
)
from src.modules.repositories.parser.javascript.javascript_parser import (
    JavaScriptParser,
)
from src.modules.repositories.parser.php.php_parser import (
    PHPParser,
)
from src.modules.repositories.parser.python.python_parser import (
    PythonParser,
)
from src.modules.repositories.parser.typescript.typescript_parser import (
    TypeScriptParser,
)

logger = get_logger(__name__)


class ParserFactory:
    """
    Generic parser registry for repository source files.

    Responsibilities
    ----------------
    - Register language parsers.
    - Resolve parser by file extension.
    - Allow future language parsers.
    - Keep parser instances reusable.
    - Remain independent of repository providers.

    Repository providers such as:

        GitHub
        GitLab
        Bitbucket
        Azure DevOps
        Local repositories

    do NOT belong in this class.

    Architecture:

        Repository Connector
                |
                v
            Local Files
                |
                v
          ParserFactory
                |
                v
          Language Parser
                |
                v
          ParsedModule
    """

    _PARSERS: dict[str, BaseParser] = {}

    _INITIALIZED = False

    # ============================================================
    # Parser Instances
    # ============================================================

    PYTHON_PARSER = PythonParser()

    JAVASCRIPT_PARSER = JavaScriptParser()

    TYPESCRIPT_PARSER = TypeScriptParser()

    PHP_PARSER = PHPParser()

    # Future parser instances can be added here:

    # JAVA_PARSER = JavaParser()
    # GO_PARSER = GoParser()
    # CSHARP_PARSER = CSharpParser()
    # KOTLIN_PARSER = KotlinParser()
    # RUST_PARSER = RustParser()

    # ============================================================
    # Initialize
    # ============================================================

    @classmethod
    def initialize(cls) -> None:
        """
        Register all built-in parsers.

        Safe to call multiple times.
        """

        if cls._INITIALIZED:
            return

        logger.info(
            "Initializing repository parser registry..."
        )

        # --------------------------------------------------------
        # Python
        # --------------------------------------------------------

        cls.register(
            parser=cls.PYTHON_PARSER,
            extensions={
                ".py",
                ".pyi",
            },
        )

        # --------------------------------------------------------
        # JavaScript
        # --------------------------------------------------------

        cls.register(
            parser=cls.JAVASCRIPT_PARSER,
            extensions={
                ".js",
                ".jsx",
                ".mjs",
                ".cjs",
            },
        )

        # --------------------------------------------------------
        # TypeScript
        # --------------------------------------------------------

        cls.register(
            parser=cls.TYPESCRIPT_PARSER,
            extensions={
                ".ts",
                ".tsx",
                ".mts",
                ".cts",
            },
        )

        # --------------------------------------------------------
        # PHP
        # --------------------------------------------------------

        cls.register(
            parser=cls.PHP_PARSER,
            extensions={
                ".php",
            },
        )

        # --------------------------------------------------------
        # Future Languages
        # --------------------------------------------------------

        # Example:
        #
        # cls.register(
        #     parser=cls.JAVA_PARSER,
        #     extensions={".java"},
        # )
        #
        # cls.register(
        #     parser=cls.GO_PARSER,
        #     extensions={".go"},
        # )
        #
        # cls.register(
        #     parser=cls.CSHARP_PARSER,
        #     extensions={".cs"},
        # )
        #
        # cls.register(
        #     parser=cls.KOTLIN_PARSER,
        #     extensions={".kt", ".kts"},
        # )
        #
        # cls.register(
        #     parser=cls.RUST_PARSER,
        #     extensions={".rs"},
        # )

        cls._INITIALIZED = True

        logger.info(
            "Repository parser registry initialized | "
            "extensions=%d",
            len(cls._PARSERS),
        )

        logger.info(
            "Supported extensions: %s",
            ", ".join(
                cls.supported_extensions()
            ),
        )

    # ============================================================
    # Get Parser
    # ============================================================

    @classmethod
    def get_parser(
        cls,
        file_path: Path,
    ) -> BaseParser | None:
        """
        Resolve a parser based on the file extension.

        Returns None when the file type is not supported.
        """

        cls.initialize()

        extension = (
            file_path.suffix.lower()
        )

        parser = cls._PARSERS.get(
            extension,
        )

        if parser is None:
            logger.debug(
                "No parser registered | "
                "file=%s extension=%s",
                file_path,
                extension,
            )

            return None

        logger.debug(
            "Parser resolved | "
            "file=%s extension=%s parser=%s",
            file_path,
            extension,
            parser.__class__.__name__,
        )

        return parser

    # ============================================================
    # Register Parser
    # ============================================================

    @classmethod
    def register(
        cls,
        *,
        parser: BaseParser,
        extensions: set[str],
    ) -> None:
        """
        Register one parser for multiple extensions.

        Example:

            ParserFactory.register(
                parser=JavaParser(),
                extensions={".java"},
            )
        """

        if not extensions:
            raise ValueError(
                "At least one parser extension is required."
            )

        for extension in extensions:

            normalized_extension = (
                extension.strip().lower()
            )

            if not normalized_extension:
                continue

            if not normalized_extension.startswith(
                "."
            ):
                normalized_extension = (
                    "." + normalized_extension
                )

            if (
                normalized_extension
                in cls._PARSERS
            ):
                logger.warning(
                    "Replacing parser registration | "
                    "extension=%s old_parser=%s "
                    "new_parser=%s",
                    normalized_extension,
                    cls._PARSERS[
                        normalized_extension
                    ].__class__.__name__,
                    parser.__class__.__name__,
                )

            cls._PARSERS[
                normalized_extension
            ] = parser

            logger.debug(
                "Parser registered | "
                "extension=%s parser=%s",
                normalized_extension,
                parser.__class__.__name__,
            )

    # ============================================================
    # Supported Extensions
    # ============================================================

    @classmethod
    def supported_extensions(
        cls,
    ) -> list[str]:
        """
        Return all registered file extensions.
        """

        cls.initialize()

        return sorted(
            cls._PARSERS.keys()
        )

    # ============================================================
    # Parser Support Check
    # ============================================================

    @classmethod
    def supports(
        cls,
        file_path: Path,
    ) -> bool:
        """
        Return True when a parser exists for the file.
        """

        return (
            cls.get_parser(file_path)
            is not None
        )

    # ============================================================
    # Reset Registry
    # ============================================================

    @classmethod
    def clear(
        cls,
    ) -> None:
        """
        Clear parser registry.

        Primarily useful for tests.
        """

        cls._PARSERS.clear()

        cls._INITIALIZED = False

        logger.debug(
            "Repository parser registry cleared."
        )