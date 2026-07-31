from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class OCRResult:
    """
    Standard OCR processing result shared across the OCR module.
    """

    success: bool
    text: str = ""
    confidence: float = 0.0
    message: str = ""

    pages: int = 1
    lines: int = 0
    words: int = 0

    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def has_text(self) -> bool:
        """
        Returns True when readable text was extracted.
        """
        return bool(self.text.strip())

    @property
    def is_failed(self) -> bool:
        """
        Returns True when OCR processing failed.
        """
        return not self.success

    @classmethod
    def success_result(
        cls,
        text: str,
        confidence: float = 1.0,
        **metadata: Any,
    ) -> "OCRResult":
        return cls(
            success=True,
            text=text,
            confidence=confidence,
            lines=len(text.splitlines()),
            words=len(text.split()),
            metadata=metadata,
        )

    @classmethod
    def no_text(
        cls,
        message: str = "No readable text detected.",
    ) -> "OCRResult":
        return cls(
            success=True,
            text="",
            confidence=0.0,
            message=message,
        )

    @classmethod
    def failure(
        cls,
        message: str,
    ) -> "OCRResult":
        return cls(
            success=False,
            text="",
            confidence=0.0,
            message=message,
        )