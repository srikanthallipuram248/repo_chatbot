from enum import Enum


class KnowledgeSource(str, Enum):
    """
    Generic knowledge-source categories.

    These values describe where information comes from.
    They are used by the intent layer and knowledge router.

    Connectors/services map themselves to these categories.
    AIEngine does not need to change when a new connector is added.
    """

    # User-provided content
    FILE = "file"
    MEDIA = "media"
    ARCHIVE = "archive"

    # Source code
    REPOSITORY = "repository"

    # Structured data
    DATABASE = "database"

    # External storage/connectors
    STORAGE = "storage"
    APPLICATION = "application"

    # External knowledge
    API = "api"
    WEB = "web"

    # Local resources
    LOCAL = "local"

    # Conversation/context
    MEMORY = "memory"

    UNKNOWN = "unknown"

    @classmethod
    def values(cls) -> list[str]:
        """Return valid source values."""
        return [
            source.value
            for source in cls
            if source != cls.UNKNOWN
        ]