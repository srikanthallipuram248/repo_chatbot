from __future__ import annotations

import uuid
from pathlib import Path

from src.modules.repositories.chunking.code_chunk import CodeChunk
from src.modules.repositories.parser.models.parsed_module import ParsedModule

class CodeChunkBuilder:

    def build(
        self,
        repository_id: uuid.UUID,
        file_path: str,
        parsed_module: ParsedModule,
    ) -> list[CodeChunk]:

        language = self._detect_language(file_path)

        chunks: list[CodeChunk] = []

        chunks.extend(
            self._build_class_chunks(
                repository_id,
                file_path,
                language,
                parsed_module.classes,
            )
        )

        chunks.extend(
            self._build_function_chunks(
                repository_id,
                file_path,
                language,
                parsed_module.functions,
            )
        )

        chunks.extend(
            self._build_api_chunks(
                repository_id,
                file_path,
                language,
                parsed_module.apis,
            )
        )

        return chunks

    def _build_class_chunks(
        self,
        repository_id: uuid.UUID,
        file_path: str,
        language: str,
        classes,
    ) -> list[CodeChunk]:

        chunks: list[CodeChunk] = []

        for cls in classes:

            chunks.append(
                CodeChunk(
                    id=uuid.uuid4(),
                    repository_id=repository_id,
                    file_path=file_path,
                    language=language,
                    chunk_type="class",
                    title=cls.name,
                    content=(
                        cls.source_code
                        or cls.docstring
                        or cls.name
                    ),
                    metadata={
                        "name": cls.name,
                        "line": cls.line,
                        "type": "class",
                    },
                )
            )

        return chunks

    def _build_function_chunks(
        self,
        repository_id: uuid.UUID,
        file_path: str,
        language: str,
        functions,
    ) -> list[CodeChunk]:

        chunks: list[CodeChunk] = []

        for function in functions:

            chunks.append(
                CodeChunk(
                    id=uuid.uuid4(),
                    repository_id=repository_id,
                    file_path=file_path,
                    language=language,
                    chunk_type="function",
                    title=function.name,
                    content=(
                        function.source_code
                        or function.docstring
                        or function.name
                    ),
                    metadata={
                        "name": function.name,
                        "line": function.line,
                        "arguments": function.arguments,
                        "type": "function",
                    },
                )
            )

        return chunks

    def _build_api_chunks(
        self,
        repository_id: uuid.UUID,
        file_path: str,
        language: str,
        apis,
    ) -> list[CodeChunk]:

        chunks: list[CodeChunk] = []

        for api in apis:

            chunks.append(
                CodeChunk(
                    id=uuid.uuid4(),
                    repository_id=repository_id,
                    file_path=file_path,
                    language=language,
                    chunk_type="api",
                    title=f"{api.method} {api.path}",
                    content=(
                        api.source_code
                        or api.function_name
                    ),
                    metadata={
                        "method": api.method,
                        "path": api.path,
                        "function_name": api.function_name,
                        "type": "api",
                    },
                )
            )

        return chunks

    @staticmethod
    def _detect_language(
        file_path: str,
    ) -> str:

        extension = Path(file_path).suffix.lower()

        mapping = {
            ".py": "python",
            ".js": "javascript",
            ".ts": "typescript",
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
            extension,
            "text",
        )