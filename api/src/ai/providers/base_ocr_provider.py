from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

import numpy as np

from src.modules.ocr.models.ocr_result import OCRResult


class BaseOCRProvider(ABC):
    """
    Generic interface for OCR providers.

    The provider must be capable of receiving any supported
    user-uploaded image and returning structured OCR results.

    OCR is responsible for text extraction only.

    It must NOT make assumptions about the image purpose, such as:
        - error screenshot
        - chart
        - document
        - code
        - UI screenshot
        - diagram
        - table

    Those decisions belong to the image-understanding layer.
    """

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Return the OCR provider name."""
        raise NotImplementedError

    @abstractmethod
    def extract_text(
        self,
        image: str | Path | np.ndarray,
        **kwargs: Any,
    ) -> OCRResult:
        """
        Extract readable text from a user-uploaded image.

        Parameters
        ----------
        image:
            Supported image path or numpy image.

        kwargs:
            Provider-specific options.

        Returns
        -------
        OCRResult
            Structured OCR result.

        Notes
        -----
        Implementations must gracefully handle:
            - blank images
            - images without text
            - low-quality images
            - very small images
            - rotated images
            - screenshots
            - scanned documents
            - tables
            - code screenshots
            - error screenshots
            - charts containing text
            - diagrams containing text

        Implementations must never fabricate text.
        """
        raise NotImplementedError

    @abstractmethod
    def is_supported(
        self,
        file_path: str | Path,
    ) -> bool:
        """
        Return whether this provider supports the supplied file.

        The implementation should inspect the file extension
        and/or format without assuming what the image contains.
        """
        raise NotImplementedError

    def validate_input(
        self,
        image: str | Path | np.ndarray,
    ) -> bool:
        """
        Generic input validation hook.

        Providers may override this when they need
        provider-specific validation.

        This base implementation only checks that the
        supplied input is of a supported type.
        """

        if isinstance(image, (str, Path)):
            return bool(str(image).strip())

        if isinstance(image, np.ndarray):
            return image.size > 0

        return False

    def supports_numpy_input(self) -> bool:
        """
        Whether the provider accepts numpy image arrays.

        Providers can override this if necessary.
        """
        return True

    def supports_file_input(self) -> bool:
        """
        Whether the provider accepts image file paths.

        Providers can override this if necessary.
        """
        return True