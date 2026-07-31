from __future__ import annotations

from pydantic import BaseModel, Field


class OCRResponse(BaseModel):
    """
    OCR extraction response.
    """

    provider: str = Field(
        description="OCR provider name."
    )

    text: str = Field(
        description="Extracted text."
    )

    characters: int = Field(
        description="Total extracted characters."
    )

    lines: int = Field(
        description="Total extracted lines."
    )

    success: bool = Field(
        description="OCR execution status."
    )