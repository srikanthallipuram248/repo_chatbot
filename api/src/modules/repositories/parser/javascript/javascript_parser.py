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


class JavaScriptParser(BaseParser):
    """
    Generic JavaScript / TypeScript parser.

    Supports:

        - JavaScript
        - TypeScript
        - Node.js
        - Express
        - React
        - CommonJS
        - ES Modules
        - NestJS
        - Next.js

    The parser produces the common ParsedModule model.

    Repository provider is intentionally irrelevant here.

    GitHub / GitLab / Bitbucket / local repositories all use
    the same parser pipeline.
    """

    # ============================================================
    # Imports
    # ============================================================

    IMPORT_PATTERN = re.compile(
        r'import\s+(.*?)\s+from\s+[\'"](.*?)[\'"]',
        re.MULTILINE,
    )

    REQUIRE_PATTERN = re.compile(
        r'(?:const|let|var)\s+(.*?)\s*=\s*require'
        r'\([\'"](.*?)[\'"]\)',
        re.MULTILINE,
    )

    DYNAMIC_IMPORT_PATTERN = re.compile(
        r'import\s*\([\'"](.*?)[\'"]\)',
        re.MULTILINE,
    )

    # ============================================================
    # Classes
    # ============================================================

    CLASS_PATTERN = re.compile(
        r'(?:export\s+default\s+)?'
        r'class\s+([A-Za-z_][A-Za-z0-9_]*)'
        r'(?:\s+extends\s+([A-Za-z0-9_.$]+))?',
        re.MULTILINE,
    )

    # ============================================================
    # Functions
    # ============================================================

    FUNCTION_PATTERN = re.compile(
        r'(?:export\s+)?'
        r'(?:default\s+)?'
        r'(?:async\s+)?'
        r'function\s+'
        r'([A-Za-z_][A-Za-z0-9_]*)'
        r'\s*\((.*?)\)',
        re.MULTILINE | re.DOTALL,
    )

    ARROW_PATTERN = re.compile(
        r'(?:export\s+)?'
        r'(?:const|let|var)\s+'
        r'([A-Za-z_][A-Za-z0-9_]*)'
        r'(?:\s*:\s*[^=]+)?'
        r'\s*=\s*'
        r'(?:async\s*)?'
        r'\((.*?)\)\s*=>',
        re.MULTILINE,
    )

    # ============================================================
    # React
    # ============================================================

    REACT_COMPONENT_PATTERN = re.compile(
        r'(?:export\s+default\s+)?'
        r'function\s+'
        r'([A-Z][A-Za-z0-9_]*)\s*\(',
        re.MULTILINE,
    )

    REACT_ARROW_COMPONENT_PATTERN = re.compile(
        r'(?:const|let|var)\s+'
        r'([A-Z][A-Za-z0-9_]*)'
        r'(?:\s*:\s*React\.FC(?:<.*?>)?)?'
        r'\s*=\s*'
        r'(?:async\s*)?'
        r'\((.*?)\)\s*=>',
        re.MULTILINE,
    )

    # ============================================================
    # Express
    # ============================================================

    EXPRESS_PATTERN = re.compile(
        r'(?:router|app)'
        r'\.(get|post|put|delete|patch|options|head|all|use)'
        r'\s*\(\s*[\'"](.+?)[\'"]',
        re.IGNORECASE,
    )

    ROUTE_PATTERN = re.compile(
        r'route\s*\(\s*[\'"](.+?)[\'"]\s*\)'
        r'\.(get|post|put|delete|patch)',
        re.IGNORECASE,
    )

    # ============================================================
    # NestJS
    # ============================================================

    NEST_CONTROLLER_PATTERN = re.compile(
        r'@Controller\s*\(\s*[\'"]?(.*?)[\'"]?\s*\)',
        re.MULTILINE,
    )

    NEST_METHOD_PATTERN = re.compile(
        r'@(Get|Post|Put|Delete|Patch)'
        r'\s*\(\s*[\'"]?(.*?)[\'"]?\s*\)',
        re.MULTILINE,
    )

    # ============================================================
    # Next.js
    # ============================================================

    NEXT_ROUTE_PATTERN = re.compile(
        r'export\s+async\s+function\s+'
        r'(GET|POST|PUT|DELETE|PATCH)',
        re.MULTILINE,
    )

    # ============================================================
    # TypeScript
    # ============================================================

    INTERFACE_PATTERN = re.compile(
        r'(?:export\s+)?'
        r'interface\s+'
        r'([A-Za-z_][A-Za-z0-9_]*)',
        re.MULTILINE,
    )

    ENUM_PATTERN = re.compile(
        r'(?:export\s+)?'
        r'enum\s+'
        r'([A-Za-z_][A-Za-z0-9_]*)',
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
        Parse JavaScript or TypeScript source code.

        The complete source is preserved in ParsedModule.source_code.
        """

        started = time.perf_counter()

        source = file_path.read_text(
            encoding="utf-8",
            errors="ignore",
        )

        suffix = file_path.suffix.lower()

        is_typescript = suffix in {
            ".ts",
            ".tsx",
            ".mts",
            ".cts",
        }

        language = (
            "typescript"
            if is_typescript
            else "javascript"
        )

        # ========================================================
        # Imports
        # ========================================================

        imports = self._parse_imports(
            source,
        )

        # ========================================================
        # Classes
        # ========================================================

        classes: list[ParsedClass] = []

        classes.extend(
            self._parse_classes(
                source,
            )
        )

        # React components are represented as classes/components
        # in the generic ParsedClass structure.
        classes.extend(
            self._parse_react_components(
                source,
            )
        )

        if is_typescript:
            classes.extend(
                self._parse_interfaces(
                    source,
                )
            )

            classes.extend(
                self._parse_enums(
                    source,
                )
            )

        # Remove duplicate classes/components.
        classes = self._deduplicate_classes(
            classes,
        )

        # ========================================================
        # Functions
        # ========================================================

        functions = self._parse_functions(
            source,
        )

        functions = self._deduplicate_functions(
            functions,
        )

        # ========================================================
        # APIs
        # ========================================================

        apis: list[ParsedAPI] = []

        apis.extend(
            self._parse_apis(
                source,
            )
        )

        apis.extend(
            self._parse_nestjs_apis(
                source,
            )
        )

        apis.extend(
            self._parse_nextjs_apis(
                source,
            )
        )

        apis = self._deduplicate_apis(
            apis,
        )

        # ========================================================
        # Framework
        # ========================================================

        framework = self._detect_framework(
            source,
            is_typescript=is_typescript,
        )

        # ========================================================
        # IMPORTANT
        #
        # Preserve the complete original source.
        #
        # Previous implementation:
        #
        #     source_code=None
        #
        # That caused module chunks to contain only metadata.
        # ========================================================

        module = ParsedModule(
            file_path=str(file_path),
            module_name=file_path.stem,
            language=language,
            docstring=None,
            source_code=source,
            imports=imports,
            classes=classes,
            functions=functions,
            apis=apis,
            metadata={
                "parser": "JavaScriptParser",
                "filename": file_path.name,
                "extension": suffix,
                "language": language,
                "framework": framework,
            },
        )

        logger.info(
            (
                "Parsed JavaScript module | "
                "file=%s "
                "language=%s "
                "source_chars=%d "
                "imports=%d "
                "classes=%d "
                "functions=%d "
                "apis=%d "
                "framework=%s "
                "time=%.2f ms"
            ),
            file_path.name,
            language,
            len(source),
            len(imports),
            len(functions),
            len(apis),
            framework,
            (time.perf_counter() - started) * 1000,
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

        # --------------------------------------------------------
        # ES Modules
        # --------------------------------------------------------

        for match in self.IMPORT_PATTERN.finditer(
            source,
        ):
            import_clause = match.group(1).strip()
            module = match.group(2).strip()

            line = (
                source[:match.start()].count("\n")
                + 1
            )

            names: list[str] = []

            default_import: str | None = None
            namespace_import: str | None = None

            parts = [
                part.strip()
                for part in import_clause.split(
                    ",",
                    1,
                )
            ]

            if parts:
                first_part = parts[0]

                if (
                    first_part
                    and not first_part.startswith("{")
                    and not first_part.startswith("*")
                ):
                    default_import = first_part

                    names.append(
                        default_import,
                    )

            named_match = re.search(
                r"\{(.*?)\}",
                import_clause,
                re.DOTALL,
            )

            if named_match:
                named_section = (
                    named_match.group(1)
                )

                for value in named_section.split(","):
                    value = value.strip()

                    if value:
                        names.append(value)

            namespace_match = re.search(
                r"\*\s+as\s+"
                r"([A-Za-z_][A-Za-z0-9_]*)",
                import_clause,
            )

            if namespace_match:
                namespace_import = (
                    namespace_match.group(1)
                )

                names.append(
                    f"* as {namespace_import}",
                )

            alias = (
                default_import
                or namespace_import
            )

            imports.append(
                ParsedImport(
                    module=module,
                    alias=alias,
                    is_relative=module.startswith("."),
                    metadata={
                        "language": "javascript",
                        "import_type": "es_module",
                        "names": names,
                        "default_import": default_import,
                        "namespace_import": namespace_import,
                        "line": line,
                    },
                )
            )

        # --------------------------------------------------------
        # CommonJS
        # --------------------------------------------------------

        for match in self.REQUIRE_PATTERN.finditer(
            source,
        ):
            variable = match.group(1).strip()
            module = match.group(2).strip()

            line = (
                source[:match.start()].count("\n")
                + 1
            )

            imports.append(
                ParsedImport(
                    module=module,
                    alias=variable or None,
                    is_relative=module.startswith("."),
                    metadata={
                        "language": "javascript",
                        "import_type": "commonjs",
                        "names": (
                            [variable]
                            if variable
                            else []
                        ),
                        "variable": variable,
                        "line": line,
                    },
                )
            )

        # --------------------------------------------------------
        # Dynamic import
        # --------------------------------------------------------

        for match in self.DYNAMIC_IMPORT_PATTERN.finditer(
            source,
        ):
            module = match.group(1).strip()

            line = (
                source[:match.start()].count("\n")
                + 1
            )

            imports.append(
                ParsedImport(
                    module=module,
                    alias=None,
                    is_relative=module.startswith("."),
                    metadata={
                        "language": "javascript",
                        "import_type": "dynamic",
                        "names": [],
                        "line": line,
                    },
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
            class_name = match.group(1)
            parent = match.group(2)

            start_line = (
                source[:match.start()].count("\n")
                + 1
            )

            source_code = self._extract_block(
                source,
                match.start(),
            )

            classes.append(
                ParsedClass(
                    name=class_name,
                    line=start_line,
                    base_classes=(
                        [parent]
                        if parent
                        else []
                    ),
                    decorators=[],
                    methods=self._extract_methods(
                        source_code,
                    ),
                    attributes=[],
                    docstring=None,
                    source_code=source_code,
                    metadata={
                        "language": "javascript",
                        "type": "class",
                    },
                )
            )

        return classes

    # ============================================================
    # React Components
    # ============================================================

    def _parse_react_components(
        self,
        source: str,
    ) -> list[ParsedClass]:

        components: list[ParsedClass] = []

        # --------------------------------------------------------
        # function App()
        # --------------------------------------------------------

        for match in self.REACT_COMPONENT_PATTERN.finditer(
            source,
        ):
            name = match.group(1)

            line = (
                source[:match.start()].count("\n")
                + 1
            )

            source_code = self._extract_block(
                source,
                match.start(),
            )

            components.append(
                ParsedClass(
                    name=name,
                    line=line,
                    base_classes=[],
                    decorators=["ReactComponent"],
                    methods=[],
                    attributes=[],
                    docstring=None,
                    source_code=source_code,
                    metadata={
                        "framework": "react",
                        "component": True,
                        "language": "javascript",
                    },
                )
            )

        # --------------------------------------------------------
        # const App = () => {}
        # --------------------------------------------------------

        for match in self.REACT_ARROW_COMPONENT_PATTERN.finditer(
            source,
        ):
            name = match.group(1)

            line = (
                source[:match.start()].count("\n")
                + 1
            )

            source_code = self._extract_block(
                source,
                match.start(),
            )

            components.append(
                ParsedClass(
                    name=name,
                    line=line,
                    base_classes=[],
                    decorators=["ReactComponent"],
                    methods=[],
                    attributes=[],
                    docstring=None,
                    source_code=source_code,
                    metadata={
                        "framework": "react",
                        "component": True,
                        "language": "javascript",
                    },
                )
            )

        return components

    # ============================================================
    # TypeScript Interfaces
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

            interfaces.append(
                ParsedClass(
                    name=name,
                    line=(
                        source[:match.start()]
                        .count("\n")
                        + 1
                    ),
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
                        "language": "typescript",
                        "type": "interface",
                    },
                )
            )

        return interfaces

    # ============================================================
    # TypeScript Enums
    # ============================================================

    def _parse_enums(
        self,
        source: str,
    ) -> list[ParsedClass]:

        enums: list[ParsedClass] = []

        for match in self.ENUM_PATTERN.finditer(
            source,
        ):
            name = match.group(1)

            enums.append(
                ParsedClass(
                    name=name,
                    line=(
                        source[:match.start()]
                        .count("\n")
                        + 1
                    ),
                    base_classes=[],
                    decorators=["enum"],
                    methods=[],
                    attributes=[],
                    docstring=None,
                    source_code=self._extract_block(
                        source,
                        match.start(),
                    ),
                    metadata={
                        "language": "typescript",
                        "type": "enum",
                    },
                )
            )

        return enums

    # ============================================================
    # Functions
    # ============================================================

    def _parse_functions(
        self,
        source: str,
    ) -> list[ParsedFunction]:

        functions: list[ParsedFunction] = []

        # --------------------------------------------------------
        # Standard functions
        # --------------------------------------------------------

        for match in self.FUNCTION_PATTERN.finditer(
            source,
        ):
            name = match.group(1)

            if not name:
                continue

            # React components are represented as ParsedClass.
            if name[0].isupper():
                continue

            args = self._split_arguments(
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
                    arguments=args,
                    decorators=[],
                    return_type=None,
                    is_async="async" in match.group(0),
                    is_method=False,
                    docstring=None,
                    source_code=source_code,
                    metadata={
                        "language": "javascript",
                        "type": "function",
                    },
                )
            )

        # --------------------------------------------------------
        # Arrow functions
        # --------------------------------------------------------

        for match in self.ARROW_PATTERN.finditer(
            source,
        ):
            name = match.group(1)

            if not name:
                continue

            if name[0].isupper():
                continue

            args = self._split_arguments(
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
                    arguments=args,
                    decorators=[],
                    return_type=None,
                    is_async="async" in match.group(0),
                    is_method=False,
                    docstring=None,
                    source_code=source_code,
                    metadata={
                        "language": "javascript",
                        "type": "arrow_function",
                    },
                )
            )

        return functions

    # ============================================================
    # Express / REST APIs
    # ============================================================

    def _parse_apis(
        self,
        source: str,
    ) -> list[ParsedAPI]:

        apis: list[ParsedAPI] = []

        for match in self.EXPRESS_PATTERN.finditer(
            source,
        ):
            method = match.group(1).upper()
            path = match.group(2)

            line = (
                source[:match.start()].count("\n")
                + 1
            )

            source_code = (
                self._extract_api_statement(
                    source,
                    match.start(),
                )
            )

            function_name = (
                self._extract_handler_name(
                    source_code,
                )
            )

            apis.append(
                ParsedAPI(
                    method=method,
                    path=path,
                    function_name=function_name,
                    line=line,
                    source_code=source_code,
                    metadata={
                        "framework": "express",
                        "language": "javascript",
                    },
                )
            )

        for match in self.ROUTE_PATTERN.finditer(
            source,
        ):
            method = match.group(2).upper()
            path = match.group(1)

            line = (
                source[:match.start()].count("\n")
                + 1
            )

            source_code = (
                self._extract_api_statement(
                    source,
                    match.start(),
                )
            )

            apis.append(
                ParsedAPI(
                    method=method,
                    path=path,
                    function_name="anonymous",
                    line=line,
                    source_code=source_code,
                    metadata={
                        "framework": "express",
                        "language": "javascript",
                    },
                )
            )

        return apis

    # ============================================================
    # NestJS APIs
    # ============================================================

    def _parse_nestjs_apis(
        self,
        source: str,
    ) -> list[ParsedAPI]:

        apis: list[ParsedAPI] = []

        controller = ""

        controller_match = (
            self.NEST_CONTROLLER_PATTERN.search(
                source,
            )
        )

        if controller_match:
            controller = (
                controller_match.group(1)
                .strip()
            )

        for match in self.NEST_METHOD_PATTERN.finditer(
            source,
        ):
            method = match.group(1).upper()
            route = (
                match.group(2).strip()
            )

            line = (
                source[:match.start()].count("\n")
                + 1
            )

            path = (
                f"/{controller}/{route}"
                .replace("//", "/")
            )

            source_code = (
                self._extract_api_statement(
                    source,
                    match.start(),
                )
            )

            apis.append(
                ParsedAPI(
                    method=method,
                    path=path,
                    function_name="unknown",
                    line=line,
                    source_code=source_code,
                    metadata={
                        "framework": "nestjs",
                        "language": "typescript",
                    },
                )
            )

        return apis

    # ============================================================
    # Next.js APIs
    # ============================================================

    def _parse_nextjs_apis(
        self,
        source: str,
    ) -> list[ParsedAPI]:

        apis: list[ParsedAPI] = []

        for match in self.NEXT_ROUTE_PATTERN.finditer(
            source,
        ):
            method = match.group(1)

            line = (
                source[:match.start()].count("\n")
                + 1
            )

            source_code = self._extract_block(
                source,
                match.start(),
            )

            apis.append(
                ParsedAPI(
                    method=method,
                    path="/",
                    function_name=method,
                    line=line,
                    source_code=source_code,
                    metadata={
                        "framework": "nextjs",
                        "language": "typescript",
                    },
                )
            )

        return apis

    # ============================================================
    # Deduplication
    # ============================================================

    @staticmethod
    def _deduplicate_classes(
        classes: list[ParsedClass],
    ) -> list[ParsedClass]:

        seen: set[tuple[str, int]] = set()
        unique: list[ParsedClass] = []

        for item in classes:
            key = (
                item.name,
                item.line,
            )

            if key in seen:
                continue

            seen.add(key)
            unique.append(item)

        return unique

    @staticmethod
    def _deduplicate_functions(
        functions: list[ParsedFunction],
    ) -> list[ParsedFunction]:

        seen: set[tuple[str, int]] = set()
        unique: list[ParsedFunction] = []

        for function in functions:
            key = (
                function.name,
                function.line,
            )

            if key in seen:
                continue

            seen.add(key)
            unique.append(function)

        return unique

    @staticmethod
    def _deduplicate_apis(
        apis: list[ParsedAPI],
    ) -> list[ParsedAPI]:

        seen: set[tuple[str, str, int]] = set()
        unique: list[ParsedAPI] = []

        for api in apis:
            key = (
                api.method,
                api.path,
                api.line,
            )

            if key in seen:
                continue

            seen.add(key)
            unique.append(api)

        return unique

    # ============================================================
    # Block Extraction
    # ============================================================

    @staticmethod
    def _extract_block(
        source: str,
        start_index: int,
    ) -> str:
        """
        Extract a balanced JavaScript block.

        Handles strings and template literals so braces inside
        strings don't incorrectly change the nesting depth.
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
    # Methods
    # ============================================================

    @staticmethod
    def _extract_methods(
        source: str,
    ) -> list[str]:

        pattern = re.compile(
            r"^\s*"
            r"(?:async\s+)?"
            r"([A-Za-z_][A-Za-z0-9_]*)"
            r"\s*\(",
            re.MULTILINE,
        )

        methods: list[str] = []

        for match in pattern.finditer(
            source,
        ):
            name = match.group(1)

            if name != "constructor":
                methods.append(name)

        return list(
            dict.fromkeys(methods)
        )

    # ============================================================
    # Arguments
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
                "<",
            ):
                depth += 1
                current.append(char)
                continue

            if char in (
                ")",
                "]",
                "}",
                ">",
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
                        value
                    )

                current = []
                continue

            current.append(char)

        value = "".join(
            current
        ).strip()

        if value:
            arguments.append(
                value
            )

        return arguments

    # ============================================================
    # Framework Detection
    # ============================================================

    @staticmethod
    def _detect_framework(
        source: str,
        *,
        is_typescript: bool,
    ) -> str | None:

        if (
            "from 'react'"
            in source
            or 'from "react"'
            in source
            or "React.FC"
            in source
            or "React.Component"
            in source
        ):
            return "react"

        if (
            "@Controller"
            in source
            or "@Injectable"
            in source
        ):
            return "nestjs"

        if (
            "express("
            in source
            or "from 'express'"
            in source
            or 'from "express"'
            in source
        ):
            return "express"

        if (
            "next/"
            in source
            or "next/server"
            in source
        ):
            return "nextjs"

        return None

    # ============================================================
    # API Utilities
    # ============================================================

    @staticmethod
    def _extract_handler_name(
        statement: str,
    ) -> str:

        patterns = [
            r",\s*"
            r"([A-Za-z_][A-Za-z0-9_]*)"
            r"\s*\)",

            r",\s*"
            r"[A-Za-z_][A-Za-z0-9_]*"
            r"\."
            r"([A-Za-z_][A-Za-z0-9_]*)",

            r"function\s+"
            r"([A-Za-z_][A-Za-z0-9_]*)",

            r"=>",
        ]

        for pattern in patterns:

            match = re.search(
                pattern,
                statement,
            )

            if match:

                if match.lastindex:
                    return match.group(1)

                return "anonymous"

        return "anonymous"

    @staticmethod
    def _extract_api_statement(
        source: str,
        start: int,
    ) -> str:

        # First try to find the end of the statement.
        end = source.find(
            ";",
            start,
        )

        if end == -1:
            return source[
                start:
            ].strip()

        return source[
            start : end + 1
        ].strip()