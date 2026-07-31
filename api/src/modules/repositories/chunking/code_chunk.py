from dataclasses import dataclass, field


@dataclass
class CodeChunk:

    id: str

    repository_id: str

    file_path: str

    language: str

    chunk_type: str

    title: str

    content: str

    metadata: dict = field(default_factory=dict)