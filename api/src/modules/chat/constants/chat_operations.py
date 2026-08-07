from enum import Enum


class ChatOperation(str, Enum):
    """
    Generic user operation.

    Operations describe WHAT the user wants to do,
    regardless of the knowledge source.
    """

    SEARCH = "search"

    READ = "read"

    LIST = "list"

    GET = "get"

    CREATE = "create"

    UPDATE = "update"

    DELETE = "delete"

    COUNT = "count"

    ANALYZE = "analyze"

    SUMMARIZE = "summarize"

    COMPARE = "compare"

    GENERATE = "generate"

    EXECUTE = "execute"

    UNKNOWN = "unknown"