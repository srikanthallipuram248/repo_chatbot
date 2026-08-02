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
            metadata={
                "module_name": module.module_name,
                "type": "module",
            },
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
                        f"Bases: {', '.join(cls.base_classes)}",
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
                    metadata={
                        "module_name": Path(file_path).stem,
                        "class_name": cls.name,
                        "line": cls.line,
                    },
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
                        f"Arguments: {', '.join(function.arguments)}",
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
                    metadata={
                        "module_name": Path(file_path).stem,
                        "function_name": function.name,
                        "line": function.line,
                        "arguments": function.arguments,
                    },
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
                    metadata={
                        "module_name": Path(file_path).stem,
                        "api_path": api.path,
                        "http_method": api.method,
                        "function_name": api.function_name,
                        "line": api.line,
                    },
                )
            )

        return chunks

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