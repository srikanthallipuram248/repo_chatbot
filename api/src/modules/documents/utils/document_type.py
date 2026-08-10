from __future__ import annotations

from pathlib import Path
from typing import Any


IMAGE_MIME_PREFIX = "image/"


def is_image_document(document: Any) -> bool:
    """
    Determine whether a document represents an image.

    MIME type is the primary source of truth.
    File extension is used only as a safe fallback for
    older/incomplete records.
    """

    mime_type = (
        getattr(document, "mime_type", None)
        or ""
    ).strip().lower()

    if mime_type.startswith(IMAGE_MIME_PREFIX):
        return True

    extension = (
        getattr(document, "file_extension", None)
        or Path(
            getattr(document, "original_file_name", None)
            or ""
        ).suffix
    )

    extension = str(extension).strip().lower()

    if extension and not extension.startswith("."):
        extension = f".{extension}"

    return extension in {
        ".jpg",
        ".jpeg",
        ".png",
        ".webp",
        ".gif",
        ".bmp",
        ".tif",
        ".tiff",
    }


def is_text_document(document: Any) -> bool:
    """
    Return True when the resource is not an image.
    """

    return not is_image_document(document)