from __future__ import annotations

import re
import time
from pathlib import Path

from src.core.logging import get_logger
from src.modules.repositories.parser.base_parser import (
    BaseParser,
)
from src.modules.repositories.parser.models.parsed_api import (
    ParsedAPI,
)
from src.modules.repositories.parser.models.parsed_class import (
    ParsedClass,
)
from src.modules.repositories.parser.models.parsed_function import (
    ParsedFunction,
)
from src.modules.repositories.parser.models.parsed_import import (
    ParsedImport,
)
from src.modules.repositories.parser.models.parsed_module import (
    ParsedModule,
)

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
    - Yii (basic)
    """

    # =====================================================
    # Imports
    # =====================================================

    USE_PATTERN = re.compile(
        r"use\s+([^;]+);",
        re.MULTILINE,
    )

    NAMESPACE_PATTERN = re.compile(
        r"namespace\s+([^;]+);",
        re.MULTILINE,
    )

    # =====================================================
    # Classes / Interfaces / Traits
    # =====================================================

    CLASS_PATTERN = re.compile(
        r"(?:abstract\s+)?class\s+([A-Za-z_][A-Za-z0-9_]*)"
        r"(?:\s+extends\s+([A-Za-z0-9_\\]+))?",
        re.MULTILINE,
    )

    INTERFACE_PATTERN = re.compile(
        r"interface\s+([A-Za-z_][A-Za-z0-9_]*)",
        re.MULTILINE,
    )

    TRAIT_PATTERN = re.compile(
        r"trait\s+([A-Za-z_][A-Za-z0-9_]*)",
        re.MULTILINE,
    )

    # =====================================================
    # Functions
    # =====================================================

    FUNCTION_PATTERN = re.compile(
        r"(?:public|private|protected)?"
        r"(?:\s+static)?"
        r"(?:\s+function)\s+"
        r"([A-Za-z_][A-Za-z0-9_]*)"
        r"\((.*?)\)",
        re.MULTILINE | re.DOTALL,
    )

    # =====================================================
    # Laravel Routes
    # =====================================================

    ROUTE_PATTERN = re.compile(
        r"Route::"
        r"(get|post|put|patch|delete|options|any)"
        r"\s*\(\s*['\"](.+?)['\"]",
        re.IGNORECASE,
    )

    # =====================================================
    # Symfony Attributes
    # =====================================================

    SYMFONY_ROUTE_PATTERN = re.compile(
        r"#\[Route\(\s*['\"](.+?)['\"]",
        re.MULTILINE,
    )

        # =====================================================
    # Parse
    # =====================================================

    def parse(
        self,
        file_path: Path,
    ) -> ParsedModule:

        started = time.perf_counter()

        source = file_path.read_text(
            encoding="utf-8",
            errors="ignore",
        )

        imports = self._parse_imports(
            source,
        )

        classes = []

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

        apis = []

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

        module = ParsedModule(
            file_path=str(file_path),
            module_name=file_path.stem,
            language="PHP",
            source_code=None,
            imports=imports,
            classes=classes,
            functions=functions,
            apis=apis,
            metadata={
                "parser": "PHPParser",
                "filename": file_path.name,
            },
        )

        logger.info(
            (
                "Parsed PHP module | "
                "file=%s "
                "imports=%d "
                "classes=%d "
                "functions=%d "
                "apis=%d "
                "time=%.2f ms"
            ),
            file_path.name,
            len(imports),
            len(classes),
            len(functions),
            len(apis),
            (time.perf_counter() - started) * 1000,
        )

        return module

    # =====================================================
    # Imports
    # =====================================================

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
                    module=namespace.group(1),
                    names=["namespace"],
                    alias=None,
                    line=1,
                )
            )

        for match in self.USE_PATTERN.finditer(
            source,
        ):

            module = match.group(1).strip()

            imports.append(
                ParsedImport(
                    module=module,
                    names=[
                        module.split("\\")[-1],
                    ],
                    alias=None,
                    line=source[
                        : match.start()
                    ].count("\n")
                    + 1,
                )
            )

        return imports


        # =====================================================
    # Classes
    # =====================================================

    def _parse_classes(
        self,
        source: str,
    ) -> list[ParsedClass]:

        classes: list[ParsedClass] = []

        for match in self.CLASS_PATTERN.finditer(source):

            name = match.group(1)

            parent = match.group(2)

            line = (
                source[:match.start()].count("\n")
                + 1
            )

            source_code = self._extract_block(
                source,
                match.start(),
            )

            classes.append(
                ParsedClass(
                    name=name,
                    line=line,
                    base_classes=(
                        [parent]
                        if parent
                        else []
                    ),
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

    # =====================================================
    # Interfaces
    # =====================================================

    def _parse_interfaces(
        self,
        source: str,
    ) -> list[ParsedClass]:

        interfaces: list[ParsedClass] = []

        for match in self.INTERFACE_PATTERN.finditer(source):

            line = (
                source[:match.start()].count("\n")
                + 1
            )

            interfaces.append(
                ParsedClass(
                    name=match.group(1),
                    line=line,
                    base_classes=[],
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

    # =====================================================
    # Traits
    # =====================================================

    def _parse_traits(
        self,
        source: str,
    ) -> list[ParsedClass]:

        traits: list[ParsedClass] = []

        for match in self.TRAIT_PATTERN.finditer(source):

            line = (
                source[:match.start()].count("\n")
                + 1
            )

            traits.append(
                ParsedClass(
                    name=match.group(1),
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

    # =====================================================
    # Utilities
    # =====================================================

    def _extract_block(
        self,
        source: str,
        start_index: int,
    ) -> str:

        first = source.find(
            "{",
            start_index,
        )

        if first == -1:
            return ""

        depth = 1

        i = first + 1

        while (
            i < len(source)
            and depth > 0
        ):

            if source[i] == "{":
                depth += 1

            elif source[i] == "}":
                depth -= 1

            i += 1

        return source[
            start_index:i
        ]


        # =====================================================
    # Functions
    # =====================================================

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
                source[:match.start()].count("\n")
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
                    },
                )
            )

        return functions

    # =====================================================
    # Laravel Routes
    # =====================================================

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
                source[:match.start()].count("\n")
                + 1
            )

            apis.append(
                ParsedAPI(
                    method=method,
                    path=path,
                    function_name="Route",
                    line=line,
                    source_code="",
                    metadata={
                        "framework": "laravel",
                        "language": "php",
                    },
                )
            )

        return apis

    # =====================================================
    # Symfony Routes
    # =====================================================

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
                source[:match.start()].count("\n")
                + 1
            )

            apis.append(
                ParsedAPI(
                    method="GET",
                    path=path,
                    function_name="Controller",
                    line=line,
                    source_code="",
                    metadata={
                        "framework": "symfony",
                        "language": "php",
                    },
                )
            )

        return apis

    # =====================================================
    # Utilities
    # =====================================================

    @staticmethod
    def _split_arguments(
        argument_string: str,
    ) -> list[str]:

        if not argument_string.strip():
            return []

        arguments: list[str] = []

        for argument in argument_string.split(","):

            argument = argument.strip()

            if not argument:
                continue

            argument = argument.split("=")[0].strip()

            argument = argument.replace("&", "")

            argument = argument.split()[-1]

            arguments.append(argument)

        return arguments