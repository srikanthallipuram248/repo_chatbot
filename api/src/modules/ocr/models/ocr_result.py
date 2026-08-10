from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class OCRResult:
    """
    Standard OCR processing result shared across the OCR module.

    This model represents OCR/extraction results only.

    Image interpretation such as:
        - error screenshot
        - chart
        - table
        - diagram
        - code
        - UI
        - document
        - photo

    belongs to the image-understanding layer.
    """

    success: bool

    text: str = ""
    confidence: float = 0.0
    message: str = ""

    pages: int = 1
    lines: int = 0
    words: int = 0

    # Indicates that processing completed successfully,
    # but no readable text was found.
    no_text: bool = False

    # Indicates that OCR returned text but confidence
    # may be too low for reliable extraction.
    low_confidence: bool = False

    metadata: dict[str, Any] = field(
        default_factory=dict,
    )

    @property
    def has_text(self) -> bool:
        """
        Return True when readable text was extracted.
        """
        return bool(self.text.strip())

    @property
    def is_failed(self) -> bool:
        """
        Return True when OCR processing failed.
        """
        return not self.success

    @property
    def is_empty(self) -> bool:
        """
        Return True when OCR completed but no text
        was available.
        """
        return self.success and not self.has_text

    @classmethod
    def success_result(
        cls,
        text: str,
        confidence: float = 1.0,
        **metadata: Any,
    ) -> "OCRResult":
        """
        Create a successful OCR result containing text.
        """

        text = text.strip()

        return cls(
            success=True,
            text=text,
            confidence=max(
                0.0,
                min(1.0, float(confidence)),
            ),
            lines=len(text.splitlines()),
            words=len(text.split()),
            no_text=not bool(text),
            low_confidence=confidence < 0.5,
            metadata=metadata,
        )

    @classmethod
    def no_text(
        cls,
        message: str = "No readable text detected.",
        **metadata: Any,
    ) -> "OCRResult":
        """
        Create a successful result where the image was
        processed but no readable text was detected.

        This is NOT an OCR failure.
        """
        return cls(
            success=True,
            text="",
            confidence=0.0,
            message=message,
            no_text=True,
            low_confidence=False,
            metadata=metadata,
        )

    @classmethod
    def failure(
        cls,
        message: str,
        **metadata: Any,
    ) -> "OCRResult":
        """
        Create a failed OCR result.
        """
        return cls(
            success=False,
            text="",
            confidence=0.0,
            message=message,
            no_text=False,
            low_confidence=False,
            metadata=metadata,
        )