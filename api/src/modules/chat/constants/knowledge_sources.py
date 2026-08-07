from enum import Enum


class KnowledgeSource(str, Enum):
    """
    Enterprise knowledge source categories.

    A knowledge source identifies WHERE information
    is retrieved from.

    New connectors should map to one of these
    categories without changing AIEngine.
    """

    # --------------------------------------------------
    # User Content
    # --------------------------------------------------

    FILE = "file"

    MEDIA = "media"

    ARCHIVE = "archive"

    # --------------------------------------------------
    # Source Code
    # --------------------------------------------------

    REPOSITORY = "repository"

    # --------------------------------------------------
    # Databases
    # --------------------------------------------------

    DATABASE = "database"

    # --------------------------------------------------
    # Cloud Storage
    # --------------------------------------------------

    STORAGE = "storage"

    # --------------------------------------------------
    # Enterprise Systems
    # --------------------------------------------------

    APPLICATION = "application"

    # --------------------------------------------------
    # External
    # --------------------------------------------------

    API = "api"

    WEB = "web"

    LOCAL = "local"

    MEMORY = "memory"

    UNKNOWN = "unknown"