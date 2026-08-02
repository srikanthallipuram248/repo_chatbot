from enum import Enum


class ResponseType(str, Enum):
    DOCUMENT = "document"
    REPOSITORY = "repository"
    IMAGE = "image"
    DRIVE = "drive"
    WEB = "web"
    HYBRID = "hybrid"
    GENERAL = "general"
    ERROR = "error"


class SectionType(str, Enum):
    OVERVIEW = "overview"

    TEXT = "text"

    BULLETS = "bullets"

    STEPS = "steps"

    TABLE = "table"

    CARDS = "cards"

    WARNING = "warning"

    TIP = "tip"

    SUMMARY = "summary"