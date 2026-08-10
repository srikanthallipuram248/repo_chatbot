from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass(slots=True)
class VisionResult:
    """
    Standard result returned by a vision/image-understanding provider.
    """

    success: bool
    content: str = ""
    message: str = ""
    confidence: float = 0.0
    image_type: str = "unknown"
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def has_content(self) -> bool:
        return bool((self.content or "").strip())

    @property
    def is_failed(self) -> bool:
        return not self.success

    @classmethod
    def success_result(
        cls,
        content: str,
        *,
        confidence: float = 1.0,
        image_type: str = "unknown",
        **metadata: Any,
    ) -> "VisionResult":
        content = (content or "").strip()

        return cls(
            success=True,
            content=content,
            confidence=max(
                0.0,
                min(1.0, float(confidence)),
            ),
            image_type=image_type or "unknown",
            metadata=metadata,
        )

    @classmethod
    def no_content(
        cls,
        message: str = (
            "No useful visual content could be identified "
            "from the uploaded image."
        ),
        **metadata: Any,
    ) -> "VisionResult":
        return cls(
            success=True,
            content="",
            message=message,
            confidence=0.0,
            image_type="unknown",
            metadata=metadata,
        )

    @classmethod
    def failure(
        cls,
        message: str,
        **metadata: Any,
    ) -> "VisionResult":
        return cls(
            success=False,
            content="",
            message=message,
            confidence=0.0,
            image_type="unknown",
            metadata=metadata,
        )


class BaseVisionProvider(ABC):
    """
    Generic interface for image-understanding providers.

    Supports:
        - screenshots
        - error screenshots
        - charts
        - tables
        - diagrams
        - architecture images
        - UI screenshots
        - scanned pages
        - code screenshots
        - general images

    Providers perform visual understanding.
    OCR remains a separate capability.
    """

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Return the provider name."""
        raise NotImplementedError

    @abstractmethod
    async def analyze(
        self,
        image: str | Path | bytes,
        *,
        prompt: str | None = None,
        **kwargs: Any,
    ) -> VisionResult:
        """
        Analyze a user-uploaded image.

        Parameters
        ----------
        image:
            Local image path, pathlib.Path, or raw image bytes.

        prompt:
            Optional user question/instruction.

        Returns
        -------
        VisionResult
            Normalized visual-analysis result.
        """
        raise NotImplementedError

    def is_supported(
        self,
        file_path: str | Path,
    ) -> bool:
        """
        Check whether the provider supports the image extension.
        """
        suffix = Path(file_path).suffix.lower()

        return suffix in {
            ".jpg",
            ".jpeg",
            ".png",
            ".webp",
            ".bmp",
            ".gif",
            ".tif",
            ".tiff",
        }
