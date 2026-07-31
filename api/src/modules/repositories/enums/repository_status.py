from enum import Enum


class RepositoryStatus(str, Enum):
    PENDING = "pending"

    CLONING = "cloning"

    SCANNING = "scanning"

    PARSING = "parsing"

    INDEXING = "indexing"

    COMPLETED = "completed"

    FAILED = "failed"