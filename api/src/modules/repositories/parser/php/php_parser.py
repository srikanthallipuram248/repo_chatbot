from __future__ import annotations

import re
import time
from pathlib import Path

from src.core.logging import get_logger
from src.modules.repositories.parser.base_parser import BaseParser
from src.modules.repositories.parser.models.parsed_api import ParsedAPI
from src.modules.repositories.parser.models.parsed_class import ParsedClass
from src.modules.repositories.parser.models.parsed_function import ParsedFunction
from src.modules.repositories.parser.models.parsed_import import ParsedImport
from src.modules.repositories.parser.models.parsed_module import ParsedModule

logger = get_logger(__name__)


class PHPParser(BaseParser):
    """
    Generic PHP parser.

    Supports:

        - Plain PHP
        - Laravel
        - Symfony
        - CodeIgniter
        - Laminas
        - Yii

    The parser produces the common ParsedModule representation used
    by the repository analysis pipeline.

    The parser is completely independent of the repository provider.

    GitHub / GitLab / Bitbucket / local repositories all produce
    the same ParsedModule structure.
    """

    # ============================================================
    # Imports
    # ============================================================

    USE_PATTERN = re.compile(
        r"use\s+([^;]+);",
        re.MULTILINE,
    )

    NAMESPACE_PATTERN = re.compile(
        r"namespace\s+([^;]+);",
        re.MULTILINE,
    )

    # ============================================================
    # Classes / Interfaces / Traits
    # ============================================================

    CLASS_PATTERN = re.compile(
        r"(?:abstract\s+|final\s+)?class\s+"
        r"([A-Za-z_][A-Za-z0-9_]*)"
        r"(?:\s+extends\s+([A-Za-z0-9_\\]+))?"
        r"(?:\s+implements\s+([^{]+))?",
        re.MULTILINE,
    )

    INTERFACE_PATTERN = re.compile(
        r"interface\s+"
        r"([A-Za-z_][A-Za-z0-9_]*)"
        r"(?:\s+extends\s+([^{]+))?",
        re.MULTILINE,
    )

    TRAIT_PATTERN = re.compile(
        r"trait\s+"
        r"([A-Za-z_][A-Za-z0-9_]*)",
        re.MULTILINE,
    )

    # ============================================================
    # Functions
    # ============================================================

    FUNCTION_PATTERN = re.compile(
        r"(?:(?:public|private|protected|"
        r"abstract|final)\s+)*"
        r"(?:static\s+)?"
        r"function\s+"
        r"([A-Za-z_][A-Za-z0-9_]*)"
        r"\s*\((.*?)\)",
        re.MULTILINE | re.DOTALL,
    )

    # ============================================================
    # Laravel Routes
    # ============================================================

    ROUTE_PATTERN = re.compile(
        r"Route::"
        r"(get|post|put|patch|delete|options|head|any)"
        r"\s*\(\s*['\"](.+?)['\"]",
        re.IGNORECASE,
    )

    # ============================================================
    # Symfony Attributes
    # ============================================================

    SYMFONY_ROUTE_PATTERN = re.compile(
        r"#\[\s*Route\s*\(\s*"
        r"['\"](.+?)['\"]",
        re.MULTILINE,
    )

    # ============================================================
    # Parse
    # ============================================================

    def parse(
        self,
        file_path: Path,
    ) -> ParsedModule:
        """
        Parse one PHP source file.

        Returns
        -------
        ParsedModule
            Language-independent representation of the PHP file.
        """

        started = time.perf_counter()

        source = file_path.read_text(
            encoding="utf-8",
            errors="ignore",
        )

        imports = self._parse_imports(
            source,
        )

        classes: list[ParsedClass] = []

        classes.extend(
            self._parse_classes(
                source,
            )
        )

        classes.extend(
            self._parse_interfaces(
                source,
            )
        )

        classes.extend(
            self._parse_traits(
                source,
            )
        )

        functions = self._parse_functions(
            source,
        )

        apis: list[ParsedAPI] = []

        apis.extend(
            self._parse_laravel_routes(
                source,
            )
        )

        apis.extend(
            self._parse_symfony_routes(
                source,
            )
        )

        # ========================================================
        # IMPORTANT
        #
        # Preserve the complete original source code.
        #
        # Your previous implementation used:
        #
        #     source_code=None
        #
        # which caused module chunks to contain metadata without
        # the actual source code.
        # ========================================================

        module = ParsedModule(
            file_path=str(file_path),
            module_name=file_path.stem,
            language="php",
            docstring=None,
            source_code=source,
            imports=imports,
            classes=classes,
            functions=functions,
            apis=apis,
            metadata={
                "parser": "PHPParser",
                "filename": file_path.name,
                "language": "php",
                "extension": file_path.suffix.lower(),
                "namespace": self._extract_namespace(
                    source,
                ),
                "framework": self._detect_framework(
                    source,
                ),
            },
        )

        logger.info(
            (
                "Parsed PHP module | "
                "file=%s "
                "source_chars=%d "
                "imports=%d "
                "classes=%d "
                "functions=%d "
                "apis=%d "
                "framework=%s "
                "time=%.2f ms"
            ),
            file_path.name,
            len(source),
            len(imports),
            len(classes),
            len(functions),
            len(apis),
            module.metadata.get("framework"),
            (
                time.perf_counter() - started
            ) * 1000,
        )

        return module

    # ============================================================
    # Imports
    # ============================================================

    def _parse_imports(
        self,
        source: str,
    ) -> list[ParsedImport]:
        imports: list[ParsedImport] = []

        namespace = self.NAMESPACE_PATTERN.search(
            source,
        )

        if namespace:
            imports.append(
                ParsedImport(
                    module=namespace.group(1).strip(),
                    names=["namespace"],
                    alias=None,
                    line=(
                        source[
                            :namespace.start()
                        ].count("\n")
                        + 1
                    ),
                )
            )

        for match in self.USE_PATTERN.finditer(
            source,
        ):
            module = match.group(1).strip()

            # Remove aliases from the searchable module path
            # only for the module field.
            module_path = module.split(
                " as ",
                1,
            )[0].strip()

            alias = None

            if " as " in module.lower():
                parts = re.split(
                    r"\s+as\s+",
                    module,
                    maxsplit=1,
                    flags=re.IGNORECASE,
                )

                if len(parts) == 2:
                    module_path = parts[0].strip()
                    alias = parts[1].strip()

            imports.append(
                ParsedImport(
                    module=module_path,
                    names=[
                        module_path.split("\\")[-1],
                    ],
                    alias=alias,
                    line=(
                        source[
                            :match.start()
                        ].count("\n")
                        + 1
                    ),
                )
            )

        return imports

    # ============================================================
    # Classes
    # ============================================================

    def _parse_classes(
        self,
        source: str,
    ) -> list[ParsedClass]:
        classes: list[ParsedClass] = []

        for match in self.CLASS_PATTERN.finditer(
            source,
        ):
            name = match.group(1)

            parent = match.group(2)

            implements = match.group(3)

            line = (
                source[
                    :match.start()
                ].count("\n")
                + 1
            )

            source_code = self._extract_block(
                source,
                match.start(),
            )

            base_classes: list[str] = []

            if parent:
                base_classes.append(
                    parent.strip()
                )

            if implements:
                base_classes.extend(
                    item.strip()
                    for item in implements.split(",")
                    if item.strip()
                )

            classes.append(
                ParsedClass(
                    name=name,
                    line=line,
                    base_classes=base_classes,
                    decorators=[],
                    methods=[],
                    attributes=[],
                    docstring=None,
                    source_code=source_code,
                    metadata={
                        "language": "php",
                        "type": "class",
                    },
                )
            )

        return classes

    # ============================================================
    # Interfaces
    # ============================================================

    def _parse_interfaces(
        self,
        source: str,
    ) -> list[ParsedClass]:
        interfaces: list[ParsedClass] = []

        for match in self.INTERFACE_PATTERN.finditer(
            source,
        ):
            name = match.group(1)

            parents = match.group(2)

            line = (
                source[
                    :match.start()
                ].count("\n")
                + 1
            )

            base_classes: list[str] = []

            if parents:
                base_classes = [
                    item.strip()
                    for item in parents.split(",")
                    if item.strip()
                ]

            interfaces.append(
                ParsedClass(
                    name=name,
                    line=line,
                    base_classes=base_classes,
                    decorators=["interface"],
                    methods=[],
                    attributes=[],
                    docstring=None,
                    source_code=self._extract_block(
                        source,
                        match.start(),
                    ),
                    metadata={
                        "language": "php",
                        "type": "interface",
                    },
                )
            )

        return interfaces

    # ============================================================
    # Traits
    # ============================================================

    def _parse_traits(
        self,
        source: str,
    ) -> list[ParsedClass]:
        traits: list[ParsedClass] = []

        for match in self.TRAIT_PATTERN.finditer(
            source,
        ):
            name = match.group(1)

            line = (
                source[
                    :match.start()
                ].count("\n")
                + 1
            )

            traits.append(
                ParsedClass(
                    name=name,
                    line=line,
                    base_classes=[],
                    decorators=["trait"],
                    methods=[],
                    attributes=[],
                    docstring=None,
                    source_code=self._extract_block(
                        source,
                        match.start(),
                    ),
                    metadata={
                        "language": "php",
                        "type": "trait",
                    },
                )
            )

        return traits

    # ============================================================
    # Functions
    # ============================================================

    def _parse_functions(
        self,
        source: str,
    ) -> list[ParsedFunction]:
        functions: list[ParsedFunction] = []

        for match in self.FUNCTION_PATTERN.finditer(
            source,
        ):
            name = match.group(1)

            arguments = self._split_arguments(
                match.group(2),
            )

            line = (
                source[
                    :match.start()
                ].count("\n")
                + 1
            )

            source_code = self._extract_block(
                source,
                match.start(),
            )

            functions.append(
                ParsedFunction(
                    name=name,
                    line=line,
                    arguments=arguments,
                    decorators=[],
                    return_type=None,
                    is_async=False,
                    is_method=True,
                    docstring=None,
                    source_code=source_code,
                    metadata={
                        "language": "php",
                        "type": "function",
                    },
                )
            )

        return functions

    # ============================================================
    # Laravel Routes
    # ============================================================

    def _parse_laravel_routes(
        self,
        source: str,
    ) -> list[ParsedAPI]:
        apis: list[ParsedAPI] = []

        for match in self.ROUTE_PATTERN.finditer(
            source,
        ):
            method = match.group(1).upper()

            path = match.group(2)

            line = (
                source[
                    :match.start()
                ].count("\n")
                + 1
            )

            route_source = self._extract_route_statement(
                source,
                match.start(),
            )

            apis.append(
                ParsedAPI(
                    method=method,
                    path=path,
                    function_name="Route",
                    line=line,
                    source_code=route_source,
                    metadata={
                        "framework": "laravel",
                        "language": "php",
                    },
                )
            )

        return apis

    # ============================================================
    # Symfony Routes
    # ============================================================

    def _parse_symfony_routes(
        self,
        source: str,
    ) -> list[ParsedAPI]:
        apis: list[ParsedAPI] = []

        for match in self.SYMFONY_ROUTE_PATTERN.finditer(
            source,
        ):
            path = match.group(1)

            line = (
                source[
                    :match.start()
                ].count("\n")
                + 1
            )

            apis.append(
                ParsedAPI(
                    method="GET",
                    path=path,
                    function_name="Controller",
                    line=line,
                    source_code=self._extract_attribute_block(
                        source,
                        match.start(),
                    ),
                    metadata={
                        "framework": "symfony",
                        "language": "php",
                    },
                )
            )

        return apis

    # ============================================================
    # Namespace
    # ============================================================

    def _extract_namespace(
        self,
        source: str,
    ) -> str | None:
        match = self.NAMESPACE_PATTERN.search(
            source,
        )

        if not match:
            return None

        return match.group(1).strip()

    # ============================================================
    # Framework Detection
    # ============================================================

    @staticmethod
    def _detect_framework(
        source: str,
    ) -> str | None:
        """
        Lightweight framework detection.

        This is intentionally heuristic.

        It should enrich metadata, not determine whether
        the source is valid PHP.
        """

        framework_signatures = (
            (
                "laravel",
                (
                    "Illuminate\\",
                    "Route::",
                    "artisan",
                ),
            ),
            (
                "symfony",
                (
                    "Symfony\\",
                    "#[Route(",
                ),
            ),
            (
                "codeigniter",
                (
                    "CodeIgniter\\",
                    "CI_Controller",
                ),
            ),
            (
                "yii",
                (
                    "Yii\\",
                    "yii\\",
                ),
            ),
            (
                "laminas",
                (
                    "Laminas\\",
                ),
            ),
        )

        for framework, signatures in framework_signatures:
            if any(
                signature in source
                for signature in signatures
            ):
                return framework

        return None

    # ============================================================
    # Block Extraction
    # ============================================================

    @staticmethod
    def _extract_block(
        source: str,
        start_index: int,
    ) -> str:
        """
        Extract a balanced PHP block.

        This is a lightweight source extractor.

        It is not intended to replace a full PHP AST parser.
        """

        first = source.find(
            "{",
            start_index,
        )

        if first == -1:
            return source[
                start_index:
            ].strip()

        depth = 1

        i = first + 1

        quote: str | None = None

        escaped = False

        while (
            i < len(source)
            and depth > 0
        ):
            char = source[i]

            if quote is not None:
                if escaped:
                    escaped = False

                elif char == "\\":
                    escaped = True

                elif char == quote:
                    quote = None

            else:
                if char in (
                    "'",
                    '"',
                    "`",
                ):
                    quote = char

                elif char == "{":
                    depth += 1

                elif char == "}":
                    depth -= 1

            i += 1

        return source[
            start_index:i
        ].strip()

    # ============================================================
    # Route Statement Extraction
    # ============================================================

    @staticmethod
    def _extract_route_statement(
        source: str,
        start_index: int,
    ) -> str:
        end = source.find(
            ";",
            start_index,
        )

        if end == -1:
            return source[
                start_index:
            ].strip()

        return source[
            start_index : end + 1
        ].strip()

    # ============================================================
    # Symfony Attribute Extraction
    # ============================================================

    @staticmethod
    def _extract_attribute_block(
        source: str,
        start_index: int,
    ) -> str:
        end = source.find(
            "]",
            start_index,
        )

        if end == -1:
            return source[
                start_index:
            ].strip()

        return source[
            start_index : end + 1
        ].strip()

    # ============================================================
    # Function Arguments
    # ============================================================

    @staticmethod
    def _split_arguments(
        argument_string: str,
    ) -> list[str]:
        if not argument_string.strip():
            return []

        arguments: list[str] = []

        current: list[str] = []

        depth = 0

        quote: str | None = None

        escaped = False

        for char in argument_string:
            if quote is not None:
                current.append(char)

                if escaped:
                    escaped = False

                elif char == "\\":
                    escaped = True

                elif char == quote:
                    quote = None

                continue

            if char in (
                "'",
                '"',
                "`",
            ):
                quote = char
                current.append(char)
                continue

            if char in (
                "(",
                "[",
                "{",
            ):
                depth += 1
                current.append(char)
                continue

            if char in (
                ")",
                "]",
                "}",
            ):
                depth = max(
                    depth - 1,
                    0,
                )
                current.append(char)
                continue

            if char == "," and depth == 0:
                value = "".join(
                    current
                ).strip()

                if value:
                    arguments.append(
                        PHPParser._clean_argument(
                            value,
                        )
                    )

                current = []
                continue

            current.append(char)

        value = "".join(
            current
        ).strip()

        if value:
            arguments.append(
                PHPParser._clean_argument(
                    value,
                )
            )

        return arguments

    @staticmethod
    def _clean_argument(
        argument: str,
    ) -> str:
        """
        Convert a PHP argument into a compact searchable
        representation while preserving its useful name/type.
        """

        argument = argument.strip()

        if not argument:
            return ""

        # Remove default value.
        if "=" in argument:
            argument = argument.split(
                "=",
                1,
            )[0].strip()

        # Remove variadic/reference markers.
        argument = argument.replace(
            "...",
            "",
        )

        argument = argument.replace(
            "&",
            "",
        )

        # Keep the variable/type tokens rather than reducing
        # everything to only the last word.
        return argument.strip()