from __future__ import annotations

import uuid
from pathlib import Path

from src.modules.repositories.chunking.code_chunk import (
    CodeChunk,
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
from src.modules.repositories.parser.models.parsed_module import (
    ParsedModule,
)


class CodeChunkBuilder:
    """
    Build searchable repository chunks.

    Chunk Types
    -----------
    - module
    - class
    - function
    - api
    """

    def build(
        self,
        repository_id: uuid.UUID,
        file_path: str,
        parsed_module: ParsedModule,
    ) -> list[CodeChunk]:

        language = self._detect_language(
            file_path,
        )

        chunks: list[CodeChunk] = []

        # ==================================================
        # Module Chunk
        # ==================================================

        chunks.append(
            self._build_module_chunk(
                repository_id,
                file_path,
                language,
                parsed_module,
            )
        )

        # ==================================================
        # Class Chunks
        # ==================================================

        chunks.extend(
            self._build_class_chunks(
                repository_id,
                file_path,
                language,
                parsed_module.classes,
            )
        )

        # ==================================================
        # Function Chunks
        # ==================================================

        chunks.extend(
            self._build_function_chunks(
                repository_id,
                file_path,
                language,
                parsed_module.functions,
            )
        )

        # ==================================================
        # API Chunks
        # ==================================================

        chunks.extend(
            self._build_api_chunks(
                repository_id,
                file_path,
                language,
                parsed_module.apis,
            )
        )

        return chunks

    # =====================================================
    # Module
    # =====================================================

    def _build_module_chunk(
        self,
        repository_id: uuid.UUID,
        file_path: str,
        language: str,
        module: ParsedModule,
    ) -> CodeChunk:

        content = "\n".join(
            filter(
                None,
                [
                    f"Module: {module.module_name}",
                    f"Language: {language}",
                    f"File: {file_path}",

                    f"Imports: {', '.join(i.module for i in module.imports)}",

                    f"Classes: {', '.join(c.name for c in module.classes)}",

                    f"Functions: {', '.join(f.name for f in module.functions)}",

                    f"APIs: {', '.join(api.method + ' ' + api.path for api in module.apis)}",

                    module.docstring,

                    module.source_code,
                ],
            )
        )

        return CodeChunk(
            id=uuid.uuid4(),
            repository_id=repository_id,
            file_path=file_path,
            language=language,
            chunk_type="module",
            title=f"Module: {module.module_name}",
            content=content,
            metadata=self._merge_metadata(
                {
                    "type": "module",

                    "module_name": module.module_name,

                    "language": language,

                    "file_name": Path(file_path).name,

                    "file_extension": Path(file_path).suffix.lower(),

                    "parser": module.metadata.get(
                        "parser",
                    ),

                    "framework": module.metadata.get(
                        "framework",
                    ),

                    "imports": [
                        imported.module
                        for imported in module.imports
                    ],

                    "classes": [
                        cls.name
                        for cls in module.classes
                    ],

                    "functions": [
                        function.name
                        for function in module.functions
                    ],

                    "apis": [
                        api.path
                        for api in module.apis
                    ],
                },
                module.metadata,
            ),
        )

    # =====================================================
    # Classes
    # =====================================================

    def _build_class_chunks(
        self,
        repository_id: uuid.UUID,
        file_path: str,
        language: str,
        classes: list[ParsedClass],
    ) -> list[CodeChunk]:

        chunks = []

        for cls in classes:

            content = "\n".join(
                filter(
                    None,
                    [
                        f"Class: {cls.name}",

                        f"Language: {language}",

                        f"Module: {Path(file_path).stem}",

                        f"Bases: {', '.join(cls.base_classes)}",

                        f"Methods: {', '.join(cls.methods)}",

                        f"Attributes: {', '.join(cls.attributes)}",

                        f"Decorators: {', '.join(cls.decorators)}",

                        cls.docstring,

                        cls.source_code,
                    ],
                )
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
                    metadata=self._merge_metadata(
                        {
                            "type": "class",

                            "module_name": Path(file_path).stem,

                            "class_name": cls.name,

                            "line": cls.line,

                            "language": language,

                            "base_classes": cls.base_classes,

                            "decorators": cls.decorators,

                            "methods": cls.methods,

                            "attributes": cls.attributes,
                        },
                        cls.metadata,
                    ),
                )
            )

        return chunks

    # =====================================================
    # Functions
    # =====================================================

    def _build_function_chunks(
        self,
        repository_id: uuid.UUID,
        file_path: str,
        language: str,
        functions: list[ParsedFunction],
    ) -> list[CodeChunk]:

        chunks = []

        for function in functions:

            content = "\n".join(
                filter(
                    None,
                    [
                        f"Function: {function.name}",

                        f"Language: {language}",

                        f"Module: {Path(file_path).stem}",

                        f"Arguments: {', '.join(function.arguments)}",

                        f"Return Type: {function.return_type}",

                        f"Async: {function.is_async}",

                        f"Method: {function.is_method}",

                        f"Decorators: {', '.join(function.decorators)}",

                        function.docstring,

                        function.source_code,
                    ],
                )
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
                    metadata=self._merge_metadata(
                        {
                            "type": "function",

                            "module_name": Path(file_path).stem,

                            "function_name": function.name,

                            "line": function.line,

                            "language": language,

                            "arguments": function.arguments,

                            "return_type": function.return_type,

                            "is_async": function.is_async,

                            "is_method": function.is_method,

                            "decorators": function.decorators,
                        },
                        function.metadata,
                    ),
                )
            )

        return chunks

    # =====================================================
    # APIs
    # =====================================================

    def _build_api_chunks(
        self,
        repository_id: uuid.UUID,
        file_path: str,
        language: str,
        apis: list[ParsedAPI],
    ) -> list[CodeChunk]:

        chunks = []

        for api in apis:

            content = "\n".join(
                filter(
                    None,
                    [
                        f"API: {api.method} {api.path}",

                        f"Handler: {api.function_name}",

                        f"Language: {language}",

                        f"Framework: {api.metadata.get('framework', '')}",

                        api.source_code,
                    ],
                )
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
                    metadata=self._merge_metadata(
                        {
                            "type": "api",

                            "module_name": Path(file_path).stem,

                            "api_path": api.path,

                            "http_method": api.method,

                            "function_name": api.function_name,

                            "line": api.line,

                            "language": language,
                        },
                        api.metadata,
                    ),
                )
            )

        return chunks




    # =====================================================
    # Metadata
    # =====================================================

    @staticmethod
    def _merge_metadata(
        *items: dict | None,
    ) -> dict:

        metadata: dict = {}

        for item in items:

            if not item:
                continue

            metadata.update(item)

        return metadata

    # =====================================================
    # Language Detection
    # =====================================================

    @staticmethod
    def _detect_language(
        file_path: str,
    ) -> str:

        mapping = {
            ".py": "python",
            ".js": "javascript",
            ".ts": "typescript",
            ".tsx": "typescript",
            ".jsx": "javascript",
            ".java": "java",
            ".go": "go",
            ".cs": "csharp",
            ".cpp": "cpp",
            ".c": "c",
            ".rs": "rust",
            ".php": "php",
            ".rb": "ruby",
            ".kt": "kotlin",
            ".swift": "swift",
        }

        return mapping.get(
            Path(file_path).suffix.lower(),
            "text",
        )