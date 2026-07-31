from dataclasses import dataclass, field


@dataclass
class KnowledgeChunk:

    id: str

    source_type: str

    source_id: str

    title: str

    content: str

    location: str

    metadata: dict = field(default_factory=dict)