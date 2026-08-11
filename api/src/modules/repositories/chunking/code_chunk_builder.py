from __future__ import annotations

import uuid
from pathlib import Path

from src.modules.repositories.chunking.code_chunk import CodeChunk
from src.modules.repositories.parser.models.parsed_api import ParsedAPI
from src.modules.repositories.parser.models.parsed_class import ParsedClass
from src.modules.repositories.parser.models.parsed_function import ParsedFunction
from src.modules.repositories.parser.models.parsed_module import ParsedModule


class CodeChunkBuilder:
    """
    Generic repository code chunk builder.

    Repository-provider independent.

    Supports repositories from:

        - GitHub
        - GitLab
        - Bitbucket
        - Azure DevOps
        - Local repositories
        - Future repository providers

    Responsibilities
    ----------------
    - Convert ParsedModule into CodeChunk objects.
    - Create file/module context.
    - Create semantic class chunks.
    - Create semantic function chunks.
    - Create semantic API chunks.
    - Split only genuinely oversized semantic chunks.
    - Avoid embedding the same complete source file multiple times.
    """

    # ============================================================
    # Chunk configuration
    # ============================================================

    MAX_CHUNK_CHARACTERS = 8000

    CHUNK_OVERLAP_CHARACTERS = 400

    MIN_CHUNK_CHARACTERS = 20

    # ============================================================
    # Public API
    # ============================================================

    def build(
        self,
        repository_id: uuid.UUID,
        file_path: str,
        parsed_module: ParsedModule,
    ) -> list[CodeChunk]:
        """
        Build semantic repository chunks.

        Strategy
        --------
        If the file contains semantic elements:

            module overview
            + class chunks
            + function chunks
            + API chunks

        The complete source is stored in semantic chunks rather than
        duplicated inside the module chunk.

        If the file contains no semantic elements:

            the module chunk contains the complete source.
        """

        language = self._detect_language(
            file_path,
        )

        chunks: list[CodeChunk] = []

        classes = parsed_module.classes or []
        functions = parsed_module.functions or []
        apis = parsed_module.apis or []

        has_semantic_elements = bool(
            classes
            or functions
            or apis
        )

        # ========================================================
        # Module
        # ========================================================

        module_chunk = self._build_module_chunk(
            repository_id=repository_id,
            file_path=file_path,
            language=language,
            module=parsed_module,
            include_source=not has_semantic_elements,
        )

        chunks.extend(
            self._split_if_needed(
                module_chunk,
            )
        )

        # ========================================================
        # Classes
        # ========================================================

        class_chunks = self._build_class_chunks(
            repository_id=repository_id,
            file_path=file_path,
            language=language,
            classes=classes,
        )

        for chunk in class_chunks:
            chunks.extend(
                self._split_if_needed(
                    chunk,
                )
            )

        # ========================================================
        # Functions
        # ========================================================

        function_chunks = self._build_function_chunks(
            repository_id=repository_id,
            file_path=file_path,
            language=language,
            functions=functions,
        )

        for chunk in function_chunks:
            chunks.extend(
                self._split_if_needed(
                    chunk,
                )
            )

        # ========================================================
        # APIs
        # ========================================================

        api_chunks = self._build_api_chunks(
            repository_id=repository_id,
            file_path=file_path,
            language=language,
            apis=apis,
        )

        for chunk in api_chunks:
            chunks.extend(
                self._split_if_needed(
                    chunk,
                )
            )

        # ========================================================
        # Remove duplicate chunks
        # ========================================================

        return self._deduplicate_chunks(
            chunks,
        )

    # ============================================================
    # Module
    # ============================================================

    def _build_module_chunk(
        self,
        *,
        repository_id: uuid.UUID,
        file_path: str,
        language: str,
        module: ParsedModule,
        include_source: bool,
    ) -> CodeChunk:
        """
        Build a file/module overview chunk.

        The complete source is included only when the file does not
        have semantic class/function/API chunks.

        This prevents large files from being embedded twice.
        """

        imports = [
            imported.module
            for imported in (module.imports or [])
            if imported.module
        ]

        classes = [
            cls.name
            for cls in (module.classes or [])
            if cls.name
        ]

        functions = [
            function.name
            for function in (module.functions or [])
            if function.name
        ]

        apis = [
            f"{api.method} {api.path}"
            for api in (module.apis or [])
            if api.method and api.path
        ]

        content_parts: list[str | None] = [
            f"Module: {module.module_name}",
            f"Language: {language}",
            f"File: {file_path}",
            self._optional_line(
                "Imports",
                ", ".join(imports),
            ),
            self._optional_line(
                "Classes",
                ", ".join(classes),
            ),
            self._optional_line(
                "Functions",
                ", ".join(functions),
            ),
            self._optional_line(
                "APIs",
                ", ".join(apis),
            ),
            module.docstring,
        ]

        if include_source:
            content_parts.append(
                module.source_code,
            )

        content = self._join_content(
            content_parts,
        )

        metadata = self._merge_metadata(
            {
                "type": "module",
                "module_name": module.module_name,
                "language": language,
                "file_name": Path(
                    file_path
                ).name,
                "file_extension": Path(
                    file_path
                ).suffix.lower(),
                "parser": (
                    module.metadata.get(
                        "parser"
                    )
                    if module.metadata
                    else None
                ),
                "framework": (
                    module.metadata.get(
                        "framework"
                    )
                    if module.metadata
                    else None
                ),
                "imports": imports,
                "classes": classes,
                "functions": functions,
                "apis": [
                    api.path
                    for api in (module.apis or [])
                    if api.path
                ],
                "contains_source": include_source,
            },
            module.metadata,
        )

        return CodeChunk(
            id=uuid.uuid4(),
            repository_id=repository_id,
            file_path=file_path,
            language=language,
            chunk_type="module",
            title=f"Module: {module.module_name}",
            content=content,
            metadata=metadata,
        )

    # ============================================================
    # Classes
    # ============================================================

    def _build_class_chunks(
        self,
        *,
        repository_id: uuid.UUID,
        file_path: str,
        language: str,
        classes: list[ParsedClass],
    ) -> list[CodeChunk]:
        """
        Build semantic class chunks.
        """

        chunks: list[CodeChunk] = []

        for cls in classes:

            content = self._join_content(
                [
                    f"Class: {cls.name}",
                    f"Language: {language}",
                    f"File: {file_path}",
                    f"Module: {Path(file_path).stem}",
                    self._optional_line(
                        "Base Classes",
                        ", ".join(
                            cls.base_classes or []
                        ),
                    ),
                    self._optional_line(
                        "Methods",
                        ", ".join(
                            cls.methods or []
                        ),
                    ),
                    self._optional_line(
                        "Attributes",
                        ", ".join(
                            cls.attributes or []
                        ),
                    ),
                    self._optional_line(
                        "Decorators",
                        ", ".join(
                            cls.decorators or []
                        ),
                    ),
                    cls.docstring,
                    cls.source_code,
                ]
            )

            if len(content) < self.MIN_CHUNK_CHARACTERS:
                continue

            metadata = self._merge_metadata(
                {
                    "type": "class",
                    "module_name": Path(
                        file_path
                    ).stem,
                    "class_name": cls.name,
                    "line": cls.line,
                    "language": language,
                    "base_classes": (
                        cls.base_classes or []
                    ),
                    "decorators": (
                        cls.decorators or []
                    ),
                    "methods": (
                        cls.methods or []
                    ),
                    "attributes": (
                        cls.attributes or []
                    ),
                },
                cls.metadata,
            )

            chunks.append(
                CodeChunk(
                    id=uuid.uuid4(),
                    repository_id=repository_id,
                    file_path=file_path,
                    language=language,
                    chunk_type="class",
                    title=f"Class: {cls.name}",
                    content=content,
                    metadata=metadata,
                )
            )

        return chunks

    # ============================================================
    # Functions
    # ============================================================

    def _build_function_chunks(
        self,
        *,
        repository_id: uuid.UUID,
        file_path: str,
        language: str,
        functions: list[ParsedFunction],
    ) -> list[CodeChunk]:
        """
        Build semantic function/method chunks.
        """

        chunks: list[CodeChunk] = []

        for function in functions:

            content = self._join_content(
                [
                    f"Function: {function.name}",
                    f"Language: {language}",
                    f"File: {file_path}",
                    f"Module: {Path(file_path).stem}",
                    self._optional_line(
                        "Arguments",
                        ", ".join(
                            function.arguments or []
                        ),
                    ),
                    self._optional_line(
                        "Return Type",
                        function.return_type,
                    ),
                    f"Async: {function.is_async}",
                    f"Method: {function.is_method}",
                    self._optional_line(
                        "Decorators",
                        ", ".join(
                            function.decorators or []
                        ),
                    ),
                    function.docstring,
                    function.source_code,
                ]
            )

            if len(content) < self.MIN_CHUNK_CHARACTERS:
                continue

            metadata = self._merge_metadata(
                {
                    "type": "function",
                    "module_name": Path(
                        file_path
                    ).stem,
                    "function_name": function.name,
                    "line": function.line,
                    "language": language,
                    "arguments": (
                        function.arguments or []
                    ),
                    "return_type": function.return_type,
                    "is_async": function.is_async,
                    "is_method": function.is_method,
                    "decorators": (
                        function.decorators or []
                    ),
                },
                function.metadata,
            )

            chunks.append(
                CodeChunk(
                    id=uuid.uuid4(),
                    repository_id=repository_id,
                    file_path=file_path,
                    language=language,
                    chunk_type="function",
                    title=f"Function: {function.name}",
                    content=content,
                    metadata=metadata,
                )
            )

        return chunks

    # ============================================================
    # APIs
    # ============================================================

    def _build_api_chunks(
        self,
        *,
        repository_id: uuid.UUID,
        file_path: str,
        language: str,
        apis: list[ParsedAPI],
    ) -> list[CodeChunk]:
        """
        Build API endpoint chunks.

        Works with any framework that produces ParsedAPI.
        """

        chunks: list[CodeChunk] = []

        for api in apis:

            content = self._join_content(
                [
                    f"API: {api.method} {api.path}",
                    f"Handler: {api.function_name}",
                    f"Language: {language}",
                    f"File: {file_path}",
                    self._optional_line(
                        "Framework",
                        (
                            api.metadata.get(
                                "framework"
                            )
                            if api.metadata
                            else None
                        ),
                    ),
                    api.source_code,
                ]
            )

            if len(content) < self.MIN_CHUNK_CHARACTERS:
                continue

            metadata = self._merge_metadata(
                {
                    "type": "api",
                    "module_name": Path(
                        file_path
                    ).stem,
                    "api_path": api.path,
                    "http_method": api.method,
                    "function_name": api.function_name,
                    "line": api.line,
                    "language": language,
                },
                api.metadata,
            )

            chunks.append(
                CodeChunk(
                    id=uuid.uuid4(),
                    repository_id=repository_id,
                    file_path=file_path,
                    language=language,
                    chunk_type="api",
                    title=f"API: {api.method} {api.path}",
                    content=content,
                    metadata=metadata,
                )
            )

        return chunks

    # ============================================================
    # Large Chunk Protection
    # ============================================================

    def _split_if_needed(
        self,
        chunk: CodeChunk,
    ) -> list[CodeChunk]:
        """
        Split only genuinely oversized chunks.
        """

        content = (
            chunk.content
            if isinstance(
                chunk.content,
                str,
            )
            else str(
                chunk.content or ""
            )
        )

        content = content.strip()

        if not content:
            return []

        if len(content) <= self.MAX_CHUNK_CHARACTERS:
            return [chunk]

        return self._split_chunk(
            chunk,
            content,
        )

    def _split_chunk(
        self,
        chunk: CodeChunk,
        content: str,
    ) -> list[CodeChunk]:
        """
        Split a large semantic chunk using overlapping windows.
        """

        chunks: list[CodeChunk] = []

        max_size = (
            self.MAX_CHUNK_CHARACTERS
        )

        overlap = min(
            self.CHUNK_OVERLAP_CHARACTERS,
            max_size // 4,
        )

        step = max(
            max_size - overlap,
            1,
        )

        total_length = len(
            content
        )

        start = 0
        part_number = 1

        while start < total_length:

            end = min(
                start + max_size,
                total_length,
            )

            piece = content[
                start:end
            ].strip()

            if piece:

                metadata = self._merge_metadata(
                    chunk.metadata,
                    {
                        "parent_chunk_id": str(
                            chunk.id
                        ),
                        "chunk_part": part_number,
                        "chunk_total_characters": total_length,
                        "chunk_split": True,
                    },
                )

                chunks.append(
                    CodeChunk(
                        id=uuid.uuid4(),
                        repository_id=chunk.repository_id,
                        file_path=chunk.file_path,
                        language=chunk.language,
                        chunk_type=chunk.chunk_type,
                        title=(
                            f"{chunk.title} "
                            f"(Part {part_number})"
                        ),
                        content=piece,
                        metadata=metadata,
                    )
                )

            if end >= total_length:
                break

            start += step
            part_number += 1

        return chunks

    # ============================================================
    # Duplicate Protection
    # ============================================================

    @staticmethod
    def _deduplicate_chunks(
        chunks: list[CodeChunk],
    ) -> list[CodeChunk]:
        """
        Remove exact duplicate chunks.

        Different semantic chunks are retained when their content
        is genuinely different.
        """

        seen: set[tuple[str, str, str]] = set()

        unique: list[CodeChunk] = []

        for chunk in chunks:

            content = (
                chunk.content
                if isinstance(
                    chunk.content,
                    str,
                )
                else str(
                    chunk.content or ""
                )
            )

            key = (
                chunk.file_path,
                chunk.chunk_type,
                content.strip(),
            )

            if key in seen:
                continue

            seen.add(key)
            unique.append(chunk)

        return unique

    # ============================================================
    # Content Helpers
    # ============================================================

    @staticmethod
    def _join_content(
        parts: list[str | None],
    ) -> str:
        """
        Join content safely while removing empty values.
        """

        cleaned: list[str] = []

        for part in parts:

            if part is None:
                continue

            value = str(part).strip()

            if not value:
                continue

            cleaned.append(value)

        return "\n".join(
            cleaned
        )

    @staticmethod
    def _optional_line(
        label: str,
        value: str | None,
    ) -> str | None:
        """
        Create a metadata line only when the value exists.
        """

        if value is None:
            return None

        value = str(value).strip()

        if not value:
            return None

        return f"{label}: {value}"

    # ============================================================
    # Metadata
    # ============================================================

    @staticmethod
    def _merge_metadata(
        *items: dict | None,
    ) -> dict:
        """
        Merge metadata dictionaries.

        Later metadata values override earlier values.
        """

        metadata: dict = {}

        for item in items:

            if not item:
                continue

            metadata.update(
                item
            )

        return metadata

    # ============================================================
    # Language Detection
    # ============================================================

    @staticmethod
    def _detect_language(
        file_path: str,
    ) -> str:
        """
        Detect language from file extension.

        Provider-independent.
        """

        mapping = {
            # Python
            ".py": "python",
            ".pyw": "python",

            # JavaScript
            ".js": "javascript",
            ".mjs": "javascript",
            ".cjs": "javascript",
            ".jsx": "javascript",

            # TypeScript
            ".ts": "typescript",
            ".tsx": "typescript",
            ".mts": "typescript",
            ".cts": "typescript",

            # Java
            ".java": "java",

            # Go
            ".go": "go",

            # C#
            ".cs": "csharp",

            # C / C++
            ".c": "c",
            ".h": "c",
            ".cc": "cpp",
            ".cpp": "cpp",
            ".cxx": "cpp",
            ".hpp": "cpp",
            ".hh": "cpp",

            # Rust
            ".rs": "rust",

            # PHP
            ".php": "php",

            # Ruby
            ".rb": "ruby",

            # Kotlin
            ".kt": "kotlin",
            ".kts": "kotlin",

            # Swift
            ".swift": "swift",

            # Dart
            ".dart": "dart",

            # Scala
            ".scala": "scala",

            # Shell
            ".sh": "shell",
            ".bash": "shell",
            ".zsh": "shell",
            ".fish": "shell",

            # SQL
            ".sql": "sql",

            # HTML
            ".html": "html",
            ".htm": "html",

            # CSS
            ".css": "css",
            ".scss": "scss",
            ".sass": "sass",
            ".less": "less",

            # Data / configuration
            ".json": "json",
            ".yaml": "yaml",
            ".yml": "yaml",
            ".xml": "xml",
            ".toml": "toml",
            ".ini": "ini",

            # Documentation
            ".md": "markdown",
            ".mdx": "mdx",

            # Vue
            ".vue": "vue",

            # Svelte
            ".svelte": "svelte",
        }

        return mapping.get(
            Path(file_path)
            .suffix
            .lower(),
            "text",
        )