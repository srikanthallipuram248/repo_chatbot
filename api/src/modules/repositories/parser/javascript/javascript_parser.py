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


class JavaScriptParser(BaseParser):
    """
    Generic JavaScript parser.

    Supports

    - Node.js
    - Express
    - React
    - CommonJS
    - ES Modules
    """

    # =====================================================
    # Import Patterns
    # =====================================================

    IMPORT_PATTERN = re.compile(
        r'import\s+(.*?)\s+from\s+[\'"](.*?)[\'"]',
        re.MULTILINE,
    )

    REQUIRE_PATTERN = re.compile(
        r'(?:const|let|var)\s+(.*?)\s*=\s*require\([\'"](.*?)[\'"]\)',
        re.MULTILINE,
    )

    DYNAMIC_IMPORT_PATTERN = re.compile(
        r'import\s*\([\'"](.*?)[\'"]\)',
        re.MULTILINE,
    )

    # =====================================================
    # Classes
    # =====================================================

    CLASS_PATTERN = re.compile(
        r"(?:export\s+default\s+)?class\s+([A-Za-z_][A-Za-z0-9_]*)"
        r"(?:\s+extends\s+([A-Za-z0-9_.$]+))?",
        re.MULTILINE,
    )

    # =====================================================
    # Functions
    # =====================================================

    FUNCTION_PATTERN = re.compile(
        r"(?:export\s+)?(?:default\s+)?(?:async\s+)?function\s+"
        r"([A-Za-z_][A-Za-z0-9_]*)\s*\((.*?)\)",
        re.MULTILINE,
    )

    ARROW_PATTERN = re.compile(
        r"(?:export\s+)?(?:const|let|var)\s+"
        r"([A-Za-z_][A-Za-z0-9_]*)"
        r"(?:\s*:\s*[^=]+)?"
        r"\s*=\s*(?:async\s*)?"
        r"\((.*?)\)\s*=>",
        re.MULTILINE,
    )

    # =====================================================
    # React Components
    # =====================================================

    REACT_COMPONENT_PATTERN = re.compile(
        r"(?:export\s+default\s+)?function\s+" r"([A-Z][A-Za-z0-9_]*)\s*\(",
        re.MULTILINE,
    )

    REACT_ARROW_COMPONENT_PATTERN = re.compile(
        r"(?:const|let|var)\s+"
        r"([A-Z][A-Za-z0-9_]*)"
        r"(?:\s*:\s*React\.FC(?:<.*?>)?)?"
        r"\s*=\s*"
        r"(?:async\s*)?"
        r"\((.*?)\)\s*=>",
        re.MULTILINE,
    )

    # =====================================================
    # Express
    # =====================================================

    EXPRESS_PATTERN = re.compile(
        r"(?:router|app)"
        r"\.(get|post|put|delete|patch|options|head|all|use)"
        r'\s*\(\s*[\'"](.+?)[\'"]',
        re.IGNORECASE,
    )

    ROUTE_PATTERN = re.compile(
        r'route\s*\(\s*[\'"](.+?)[\'"]\s*\)' r"\.(get|post|put|delete|patch)",
        re.IGNORECASE,
    )

    # =====================================================
    # NestJS
    # =====================================================

    NEST_CONTROLLER_PATTERN = re.compile(
        r'@Controller\s*\(\s*[\'"]?(.*?)[\'"]?\s*\)',
        re.MULTILINE,
    )

    NEST_METHOD_PATTERN = re.compile(
        r"@(Get|Post|Put|Delete|Patch)" r'\s*\(\s*[\'"]?(.*?)[\'"]?\s*\)',
        re.MULTILINE,
    )

    # =====================================================
    # Next.js App Router
    # =====================================================

    NEXT_ROUTE_PATTERN = re.compile(
        r"export\s+async\s+function\s+" r"(GET|POST|PUT|DELETE|PATCH)",
        re.MULTILINE,
    )

    # =====================================================
    # TypeScript
    # =====================================================

    INTERFACE_PATTERN = re.compile(
        r"interface\s+([A-Za-z_][A-Za-z0-9_]*)",
        re.MULTILINE,
    )

    ENUM_PATTERN = re.compile(
        r"enum\s+([A-Za-z_][A-Za-z0-9_]*)",
        re.MULTILINE,
    )

    def parse(
        self,
        file_path: Path,
    ) -> ParsedModule:

        started = time.perf_counter()

        source = file_path.read_text(
            encoding="utf-8",
            errors="ignore",
        )

        imports = self._parse_imports(source)

        classes = []

        classes.extend(self._parse_classes(source))
        classes.extend(self._parse_react_components(source))
        classes.extend(self._parse_interfaces(source))
        classes.extend(self._parse_enums(source))

        functions = self._parse_functions(source)

        # Remove duplicate functions
        seen = set()
        unique_functions = []

        for function in functions:
            key = (
                function.name,
                function.line,
            )

            if key in seen:
                continue

            seen.add(key)
            unique_functions.append(function)

        functions = unique_functions

        apis = []

        apis.extend(self._parse_apis(source))

        apis.extend(self._parse_nestjs_apis(source))

        apis.extend(self._parse_nextjs_apis(source))

        seen = set()
        unique_apis = []

        for api in apis:

            key = (
                api.method,
                api.path,
            )

            if key in seen:
                continue

            seen.add(key)

            unique_apis.append(api)

        apis = unique_apis

        module = ParsedModule(
            file_path=str(file_path),
            module_name=file_path.stem,
            language=(
                "TypeScript"
                if file_path.suffix.lower() in [".ts", ".tsx"]
                else "JavaScript"
            ),
            source_code=None,
            imports=imports,
            classes=classes,
            functions=functions,
            apis=apis,
            metadata={
                "parser": "JavaScriptParser",
                "filename": file_path.name,
            },
        )

        logger.info(
            (
                "Parsed JavaScript module | "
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
        """
        Parse JavaScript / TypeScript imports.

        Language-independent fields are stored directly on
        ParsedImport.

        JavaScript / TypeScript-specific information is stored
        inside metadata.
        """

        imports: list[ParsedImport] = []

        # =========================================================
        # ES Modules
        # =========================================================

        for match in self.IMPORT_PATTERN.finditer(
            source,
        ):

            import_clause = match.group(1).strip()
            module = match.group(2).strip()

            line = (
                source[: match.start()].count("\n") + 1
            )

            names: list[str] = []
            default_import: str | None = None
            namespace_import: str | None = None

            # -----------------------------------------------------
            # Default import
            #
            # import React from "react"
            # -----------------------------------------------------

            if import_clause:

                parts = [
                    part.strip()
                    for part in import_clause.split(
                        ",",
                        1,
                    )
                ]

                first_part = parts[0]

                if (
                    first_part
                    and not first_part.startswith("{")
                    and not first_part.startswith("*")
                ):
                    default_import = first_part

                    names.append(
                        default_import
                    )

            # -----------------------------------------------------
            # Named imports
            #
            # import { useState, useEffect } from "react"
            # -----------------------------------------------------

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

            # -----------------------------------------------------
            # Namespace import
            #
            # import * as React from "react"
            # -----------------------------------------------------

            namespace_match = re.search(
                r"\*\s+as\s+([A-Za-z_][A-Za-z0-9_]*)",
                import_clause,
            )

            if namespace_match:

                namespace_import = (
                    namespace_match.group(1)
                )

                names.append(
                    f"* as {namespace_import}"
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

        # =========================================================
        # CommonJS require(...)
        # =========================================================

        for match in self.REQUIRE_PATTERN.finditer(
            source,
        ):

            variable = match.group(1).strip()
            module = match.group(2).strip()

            line = (
                source[: match.start()].count("\n") + 1
            )

            imports.append(
                ParsedImport(
                    module=module,
                    alias=variable or None,
                    is_relative=module.startswith("."),
                    metadata={
                        "language": "javascript",
                        "import_type": "commonjs",
                        "names": [variable] if variable else [],
                        "variable": variable,
                        "line": line,
                    },
                )
            )

        # =========================================================
        # Dynamic import(...)
        # =========================================================

        for match in self.DYNAMIC_IMPORT_PATTERN.finditer(
            source,
        ):

            module = match.group(1).strip()

            line = (
                source[: match.start()].count("\n") + 1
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
    # Classes
    # =====================================================

    def _parse_classes(
        self,
        source: str,
    ) -> list[ParsedClass]:

        classes: list[ParsedClass] = []

        for match in self.CLASS_PATTERN.finditer(source):

            class_name = match.group(1)

            parent = match.group(2)

            start_line = source[: match.start()].count("\n") + 1

            source_code = self._extract_block(
                source,
                match.start(),
            )

            classes.append(
                ParsedClass(
                    name=class_name,
                    line=start_line,
                    base_classes=([parent] if parent else []),
                    decorators=[],
                    methods=self._extract_methods(
                        source_code,
                    ),
                    attributes=[],
                    docstring=None,
                    source_code=source_code,
                    metadata={
                        "language": "javascript",
                    },
                )
            )

        return classes

    # =====================================================
    # React Components
    # =====================================================

    def _parse_react_components(
        self,
        source: str,
    ) -> list[ParsedClass]:

        components: list[ParsedClass] = []

        # -----------------------------------------
        # function App()
        # -----------------------------------------

        for match in self.REACT_COMPONENT_PATTERN.finditer(
            source,
        ):

            name = match.group(1)

            line = source[: match.start()].count("\n") + 1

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
                    },
                )
            )

        # -----------------------------------------
        # const App = ()=>{}
        # -----------------------------------------

        for match in self.REACT_ARROW_COMPONENT_PATTERN.finditer(
            source,
        ):

            name = match.group(1)

            line = source[: match.start()].count("\n") + 1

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
                    },
                )
            )

        return components

    # =====================================================
    # TypeScript Interfaces
    # =====================================================

    def _parse_interfaces(
        self,
        source: str,
    ) -> list[ParsedClass]:

        interfaces = []

        for match in self.INTERFACE_PATTERN.finditer(
            source,
        ):

            name = match.group(1)

            interfaces.append(
                ParsedClass(
                    name=name,
                    line=source[: match.start()].count("\n") + 1,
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

    # =====================================================
    # TypeScript Enums
    # =====================================================

    def _parse_enums(
        self,
        source: str,
    ) -> list[ParsedClass]:

        enums = []

        for match in self.ENUM_PATTERN.finditer(
            source,
        ):

            name = match.group(1)

            enums.append(
                ParsedClass(
                    name=name,
                    line=source[: match.start()].count("\n") + 1,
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

    # =====================================================
    # Utilities
    # =====================================================

    def _extract_methods(
        self,
        source: str,
    ) -> list[str]:

        pattern = re.compile(
            r"^\s*(?:async\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*\(",
            re.MULTILINE,
        )

        methods: list[str] = []

        for match in pattern.finditer(source):

            name = match.group(1)

            if name != "constructor":
                methods.append(name)

        return methods

    def _extract_block(
        self,
        source: str,
        start_index: int,
    ) -> str:
        """
        Extract a complete JavaScript block using
        brace matching.
        """

        first = source.find(
            "{",
            start_index,
        )

        if first == -1:
            return ""

        depth = 1

        i = first + 1

        while i < len(source) and depth > 0:

            if source[i] == "{":
                depth += 1

            elif source[i] == "}":
                depth -= 1

            i += 1

        return source[start_index:i]

    # =====================================================
    # Functions
    # =====================================================

    def _parse_functions(
        self,
        source: str,
    ) -> list[ParsedFunction]:

        functions: list[ParsedFunction] = []

        # -----------------------------------------
        # Standard Functions
        # -----------------------------------------

        for match in self.FUNCTION_PATTERN.finditer(
            source,
        ):

            name = match.group(1)

            # Skip React Components
            if name and name[0].isupper():
                continue

            args = self._split_arguments(
                match.group(2),
            )

            line = source[: match.start()].count("\n") + 1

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
                    },
                )
            )

        # -----------------------------------------
        # Arrow Functions
        # -----------------------------------------

        for match in self.ARROW_PATTERN.finditer(
            source,
        ):

            name = match.group(1)

            # Skip React Components
            if name and name[0].isupper():
                continue

            args = self._split_arguments(
                match.group(2),
            )

            line = source[: match.start()].count("\n") + 1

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

    # =====================================================
    # Function Utilities
    # =====================================================

    @staticmethod
    def _split_arguments(
        argument_string: str,
    ) -> list[str]:

        if not argument_string.strip():
            return []

        return [
            argument.strip()
            for argument in argument_string.split(",")
            if argument.strip()
        ]


    @staticmethod
    def _is_typescript_import(
        source: str,
        position: int,
    ) -> bool:
        """
        Best-effort detection of whether an import belongs
        to TypeScript syntax.

        The parser itself determines the final module language
        from the file extension, so this metadata is only
        informational.
        """

        return False


    # =====================================================
    # Express / REST APIs
    # =====================================================

    def _parse_apis(
        self,
        source: str,
    ) -> list[ParsedAPI]:

        apis: list[ParsedAPI] = []

        # -------------------------------------------------
        # app.get(), router.post(), etc.
        # -------------------------------------------------

        for match in self.EXPRESS_PATTERN.finditer(
            source,
        ):

            method = match.group(1).upper()

            path = match.group(2)

            line = source[: match.start()].count("\n") + 1

            source_code = self._extract_api_statement(
                source,
                match.start(),
            )

            function_name = self._extract_handler_name(
                source_code,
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

        # -------------------------------------------------
        # route("/users").get(...)
        # -------------------------------------------------

        for match in self.ROUTE_PATTERN.finditer(
            source,
        ):

            method = match.group(2).upper()

            path = match.group(1)

            line = source[: match.start()].count("\n") + 1

            apis.append(
                ParsedAPI(
                    method=method,
                    path=path,
                    function_name="anonymous",
                    line=line,
                    source_code="",
                    metadata={
                        "framework": "express",
                        "language": "javascript",
                    },
                )
            )

        return apis

    # =====================================================
    # NestJS APIs
    # =====================================================

    def _parse_nestjs_apis(
        self,
        source: str,
    ) -> list[ParsedAPI]:

        apis = []

        controller = ""

        controller_match = self.NEST_CONTROLLER_PATTERN.search(
            source,
        )

        if controller_match:
            controller = controller_match.group(1)

        for match in self.NEST_METHOD_PATTERN.finditer(
            source,
        ):

            method = match.group(1).upper()

            route = match.group(2)

            line = source[: match.start()].count("\n") + 1

            apis.append(
                ParsedAPI(
                    method=method,
                    path=f"/{controller}/{route}".replace(
                        "//",
                        "/",
                    ),
                    function_name="unknown",
                    line=line,
                    source_code="",
                    metadata={
                        "framework": "nestjs",
                        "language": "typescript",
                    },
                )
            )

        return apis

    # =====================================================
    # Next.js APIs
    # =====================================================

    def _parse_nextjs_apis(
        self,
        source: str,
    ) -> list[ParsedAPI]:

        apis = []

        for match in self.NEXT_ROUTE_PATTERN.finditer(
            source,
        ):

            method = match.group(1)

            line = source[: match.start()].count("\n") + 1

            apis.append(
                ParsedAPI(
                    method=method,
                    path="/",
                    function_name=method,
                    line=line,
                    source_code="",
                    metadata={
                        "framework": "nextjs",
                        "language": "typescript",
                    },
                )
            )

        return apis

    # =====================================================
    # API Utilities
    # =====================================================

    @staticmethod
    def _extract_handler_name(
        statement: str,
    ) -> str:

        patterns = [
            # router.get("/", login)
            r",\s*([A-Za-z_][A-Za-z0-9_]*)\s*\)",
            # router.get("/", auth.login)
            r",\s*[A-Za-z_][A-Za-z0-9_]*\.([A-Za-z_][A-Za-z0-9_]*)",
            # router.get("/", async function login()
            r"function\s+([A-Za-z_][A-Za-z0-9_]*)",
            # router.get("/", (req,res)=>{})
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

        end = source.find(
            ";",
            start,
        )

        if end == -1:

            end = len(source)

        return source[start:end]
