from enum import Enum


class ChatIntent(str, Enum):
    """
    Supported chatbot intents.
    """

    GENERAL = "general"

    DOCUMENT = "document"

    REPOSITORY = "repository"

    DATABASE = "database"

    GOOGLE_DRIVE = "google_drive"

    WEB = "web"

    IMAGE = "image"

    DASHBOARD = "dashboard"