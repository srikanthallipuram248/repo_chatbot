from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

import numpy as np

from src.modules.ocr.models.ocr_result import OCRResult


class BaseOCRProvider(ABC):
    """
    Base interface for all OCR providers.

    Every OCR engine (PaddleOCR, EasyOCR, Tesseract, Azure OCR,
    Google Vision, etc.) must implement this interface.
    """

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Return the provider name."""
        raise NotImplementedError

    @abstractmethod
    def extract_text(
        self,
        image: str | Path | np.ndarray,
        **kwargs: Any,
    ) -> OCRResult:
        """
        Extract text from an image or document.

        Returns
        -------
        OCRResult
            Structured OCR response.
        """
        raise NotImplementedError

    @abstractmethod
    def is_supported(
        self,
        file_path: str | Path,
    ) -> bool:
        """
        Check whether the provider supports the given file.
        """
        raise NotImplementedError