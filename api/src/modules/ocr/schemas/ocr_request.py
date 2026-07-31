from __future__ import annotations

from pydantic import BaseModel, Field


class OCRRequest(BaseModel):
    """
    OCR request options.
    """

    language: str = Field(
        default="en",
        description="OCR language.",
    )

    preprocess: bool = Field(
        default=True,
        description="Apply image preprocessing before OCR.",
    )