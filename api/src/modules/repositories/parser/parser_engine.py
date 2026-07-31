from __future__ import annotations

import logging
from pathlib import Path

from src.modules.repositories.parser.models.parsed_module import (
    ParsedModule,
)
from src.modules.repositories.parser.parser_factory import (
    ParserFactory,
)

logger = logging.getLogger(__name__)


class ParserEngine:
    """
    Coordinates repository file parsing.

    Responsibilities:
    - Resolve the appropriate parser
    - Execute parsing
    - Handle parser failures
    - Return a ParsedModule
    """

    def __init__(
        self,
        parser_factory: ParserFactory | None = None,
    ) -> None:
        self._parser_factory = parser_factory or ParserFactory()

    def parse(
        self,
        file_path: Path,
    ) -> ParsedModule | None:

        parser = self._parser_factory.get_parser(
            file_path,
        )

        if parser is None:
            logger.debug(
                "No parser available for file: %s",
                file_path,
            )
            return None

        logger.debug(
            "Parsing %s using %s",
            file_path,
            parser.__class__.__name__,
        )

        try:
            return parser.parse(
                file_path,
            )

        except Exception:
            logger.exception(
                "Parser failed for file: %s",
                file_path,
            )
            return None