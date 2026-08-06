from __future__ import annotations

import re
from pathlib import Path
from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session

from src.core.logging import get_logger
from src.modules.repositories.repositories.repository_repository import (
    RepositoryRepository,
)
from src.modules.repositories.repositories.repository_file_repository import (
    RepositoryFileRepository,
)
from src.modules.repositories.models.repository_file_model import (
    RepositoryFileModel,
)

logger = get_logger(__name__)


class RepositorySymbolService:
    """
    Repository Symbol Service.

    Responsibilities
    ----------------
    - Extract classes
    - Extract functions
    - Extract interfaces
    - Extract enums
    - Extract decorators
    - Extract constants
    - Generic for any repository provider
    """

    def __init__(
        self,
        db: Session,
    ) -> None:

        self.repository_repository = (
            RepositoryRepository(db)
        )

        self.file_repository = (
            RepositoryFileRepository(db)
        )

    def analyze(
        self,
        repository_id: UUID,
    ) -> dict[str, Any]:
        """
        Analyze repository symbols.
        """

        repository = (
            self.repository_repository.get_by_id(
                repository_id,
            )
        )

        if repository is None:
            raise ValueError(
                "Repository not found.",
            )

        if not repository.local_path:
            raise ValueError(
                "Repository has not been cloned.",
            )

        files = (
            self.file_repository.get_by_repository_id(
                repository_id,
            )
        )

        logger.info(
            "Analyzing repository symbols | repository=%s files=%d",
            repository_id,
            len(files),
        )

        symbols: list[dict[str, Any]] = []

        for file in files:

            symbols.extend(
                self._extract_symbols(
                    repository_root=repository.local_path,
                    file=file,
                )
            )

        logger.info(
            "Repository symbol analysis completed | symbols=%d",
            len(symbols),
        )

        return {
            "repository_id": repository_id,
            "total_symbols": len(symbols),
            "symbols": symbols,
        }
    
    def _extract_symbols(
        self,
        *,
        repository_root: str,
        file: RepositoryFileModel,
    ) -> list[dict[str, Any]]:
        """
        Extract symbols from a repository file.
        """

        file_path = (
            Path(repository_root)
            / file.path
        ).resolve()

        if not file_path.exists():

            logger.warning(
                "Repository file not found: %s",
                file.path,
            )

            return []

        try:

            text = file_path.read_text(
                encoding="utf-8",
                errors="ignore",
            )

        except Exception:

            logger.exception(
                "Unable to read repository file: %s",
                file.path,
            )

            return []

        extension = (
            file_path.suffix.lower()
        )

        symbols: list[dict[str, Any]] = []

        for line_number, line in enumerate(
            text.splitlines(),
            start=1,
        ):

            symbol = self._parse_symbol(
                extension=extension,
                line=line,
            )

            if symbol is None:
                continue

            symbol["path"] = (
                file.path.replace(
                    "\\",
                    "/",
                )
            )

            symbol["line"] = line_number

            symbols.append(
                symbol,
            )

        return symbols


    def _parse_symbol(
        self,
        *,
        extension: str,
        line: str,
    ) -> dict[str, Any] | None:
        """
        Dispatch symbol parser
        based on file extension.
        """

        if extension == ".py":
            return self._parse_python(
                line,
            )

        if extension in {
            ".ts",
            ".tsx",
            ".js",
            ".jsx",
        }:
            return self._parse_typescript(
                line,
            )

        if extension == ".java":
            return self._parse_java(
                line,
            )

        if extension == ".go":
            return self._parse_go(
                line,
            )

        return self._parse_generic(
            line,
        )
    
    
    def _parse_python(
        self,
        line: str,
    ) -> dict[str, Any] | None:
        """
        Parse Python symbols.
        """

        line = line.strip()

        if not line:
            return None

        if line.startswith("@"):
            return {
                "type": "decorator",
                "name": line[1:],
                "signature": line,
            }

        class_match = re.match(
            r"^class\s+([A-Za-z_][A-Za-z0-9_]*)",
            line,
        )

        if class_match:
            return {
                "type": "class",
                "name": class_match.group(1),
                "signature": line,
            }

        async_match = re.match(
            r"^async\s+def\s+([A-Za-z_][A-Za-z0-9_]*)",
            line,
        )

        if async_match:
            return {
                "type": "function",
                "name": async_match.group(1),
                "signature": line,
            }

        function_match = re.match(
            r"^def\s+([A-Za-z_][A-Za-z0-9_]*)",
            line,
        )

        if function_match:
            return {
                "type": "function",
                "name": function_match.group(1),
                "signature": line,
            }

        constant_match = re.match(
            r"^([A-Z][A-Z0-9_]*)\s*=",
            line,
        )

        if constant_match:
            return {
                "type": "constant",
                "name": constant_match.group(1),
                "signature": line,
            }

        return None

    
    
    def _parse_typescript(
        self,
        line: str,
    ) -> dict[str, Any] | None:
        """
        Parse TypeScript / JavaScript symbols.
        """

        line = line.strip()

        if not line:
            return None

        patterns = [
            ("class", r"^(?:export\s+)?class\s+([A-Za-z_][A-Za-z0-9_]*)"),
            ("interface", r"^(?:export\s+)?interface\s+([A-Za-z_][A-Za-z0-9_]*)"),
            ("enum", r"^(?:export\s+)?enum\s+([A-Za-z_][A-Za-z0-9_]*)"),
            ("function", r"^(?:export\s+)?function\s+([A-Za-z_][A-Za-z0-9_]*)"),
            ("function", r"^(?:export\s+)?const\s+([A-Za-z_][A-Za-z0-9_]*)\s*="),
            ("function", r"^(?:export\s+)?async\s+function\s+([A-Za-z_][A-Za-z0-9_]*)"),
        ]

        for symbol_type, pattern in patterns:

            match = re.match(
                pattern,
                line,
            )

            if match:

                return {
                    "type": symbol_type,
                    "name": match.group(1),
                    "signature": line,
                }

        return None


    def _parse_java(
        self,
        line: str,
    ) -> dict[str, Any] | None:
        """
        Parse Java symbols.
        """

        line = line.strip()

        if not line:
            return None

        class_match = re.search(
            r"\bclass\s+([A-Za-z_][A-Za-z0-9_]*)",
            line,
        )

        if class_match:
            return {
                "type": "class",
                "name": class_match.group(1),
                "signature": line,
            }

        interface_match = re.search(
            r"\binterface\s+([A-Za-z_][A-Za-z0-9_]*)",
            line,
        )

        if interface_match:
            return {
                "type": "interface",
                "name": interface_match.group(1),
                "signature": line,
            }

        enum_match = re.search(
            r"\benum\s+([A-Za-z_][A-Za-z0-9_]*)",
            line,
        )

        if enum_match:
            return {
                "type": "enum",
                "name": enum_match.group(1),
                "signature": line,
            }

        method_match = re.search(
            r"(?:public|private|protected)?\s*(?:static\s+)?[\w<>]+\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(",
            line,
        )

        if method_match:
            return {
                "type": "method",
                "name": method_match.group(1),
                "signature": line,
            }

        return None


    def _parse_go(
        self,
        line: str,
    ) -> dict[str, Any] | None:
        """
        Parse Go symbols.
        """

        line = line.strip()

        if not line:
            return None

        type_match = re.match(
            r"^type\s+([A-Za-z_][A-Za-z0-9_]*)",
            line,
        )

        if type_match:
            return {
                "type": "class",
                "name": type_match.group(1),
                "signature": line,
            }

        func_match = re.match(
            r"^func\s+(?:\([^)]+\)\s*)?([A-Za-z_][A-Za-z0-9_]*)",
            line,
        )

        if func_match:
            return {
                "type": "function",
                "name": func_match.group(1),
                "signature": line,
            }

        return None


    def _parse_generic(
        self,
        line: str,
    ) -> dict[str, Any] | None:
        """
        Generic parser used for unsupported languages.
        """

        line = line.strip()

        if not line:
            return None

        generic_patterns = [
            ("class", r"^class\s+([A-Za-z_][A-Za-z0-9_]*)"),
            ("interface", r"^interface\s+([A-Za-z_][A-Za-z0-9_]*)"),
            ("enum", r"^enum\s+([A-Za-z_][A-Za-z0-9_]*)"),
            ("function", r"^function\s+([A-Za-z_][A-Za-z0-9_]*)"),
        ]

        for symbol_type, pattern in generic_patterns:

            match = re.match(
                pattern,
                line,
            )

            if match:

                return {
                    "type": symbol_type,
                    "name": match.group(1),
                    "signature": line,
                }

        return None