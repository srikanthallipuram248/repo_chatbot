from __future__ import annotations

import time
from pathlib import Path
from typing import Any

from src.ai.providers.base_ocr_provider import BaseOCRProvider
from src.ai.providers.provider_factory import ProviderFactory
from src.core.logging import get_logger
from src.modules.ocr.models.ocr_result import OCRResult
from src.modules.ocr.services.image_preprocessor import ImagePreprocessor
from src.modules.ocr.services.text_postprocessor import TextPostprocessor
from src.modules.ocr.utils.file_validator import FileValidator

logger = get_logger(__name__)


class OCRService:
    """
    Generic OCR capability.

    Responsibilities
    ----------------
    - Validate an image.
    - Preprocess the image.
    - Execute OCR through the configured provider.
    - Clean the extracted text.
    - Return a normalized OCRResult.

    This service does NOT:
    - detect user intent
    - search uploaded files
    - list images
    - store files
    - generate final AI answers
    - perform visual/image understanding

    Those responsibilities belong to other capabilities.
    """

    def __init__(
        self,
        provider: BaseOCRProvider | None = None,
        preprocessor: ImagePreprocessor | None = None,
        postprocessor: TextPostprocessor | None = None,
    ) -> None:

        self._provider = (
            provider
            if provider is not None
            else ProviderFactory.get_ocr_provider()
        )

        self._preprocessor = (
            preprocessor
            if preprocessor is not None
            else ImagePreprocessor()
        )

        self._postprocessor = (
            postprocessor
            if postprocessor is not None
            else TextPostprocessor()
        )

    # ==========================================================
    # Generic Capability Entry Point
    # ==========================================================

    async def execute(
        self,
        *,
        operation: str | None = None,
        image_path: str | Path | None = None,
        **_: Any,
    ) -> OCRResult:
        """
        Generic OCR capability entry point.

        Supports any image type accepted by the configured
        OCR provider.

        OCR only extracts visible text. Image interpretation
        is handled by the vision/image-analysis layer.
        """

        if image_path is None:
            return OCRResult.failure(
                message="No image was provided for OCR.",
            )

        image_path = Path(image_path)

        try:
            self._validate(image_path)
        except Exception as exc:
            logger.warning(
                "Image validation failed | file=%s | error=%s",
                image_path,
                exc,
            )

            return OCRResult.failure(
                message=str(exc),
            )

        return self.extract_text(
            image_path=image_path,
        )

    # ==========================================================
    # OCR
    # ==========================================================

    def extract_text(
        self,
        image_path: str | Path,
    ) -> OCRResult:
        """
        Extract and clean text from an image.

        Pipeline:

            File
              ↓
            Validation
              ↓
            Preprocessing
              ↓
            OCR Provider
              ↓
            Postprocessing
              ↓
            OCRResult
        """

        started = time.perf_counter()
        image_path = Path(image_path)

        logger.info(
            "OCR started | file=%s",
            image_path,
        )

        try:
            self._validate(image_path)

            image = self._preprocessor.preprocess(
                image_path,
            )

            if image is None:
                return OCRResult.no_text(
                    "No useful image content was available for OCR.",
                )

            result = self._provider.extract_text(
                image,
            )

            if not result.success:
                logger.warning(
                    "OCR provider failed | file=%s | error=%s",
                    image_path,
                    result.message,
                )

                return result

            result.text = self._postprocessor.clean(
                result.text or "",
            )

            if not result.text.strip():
                logger.info(
                    "OCR completed but no readable text was found | file=%s",
                    image_path.name,
                )

                return OCRResult.no_text(
                    "No readable text was detected in the image.",
                )

            result.lines = len(
                result.text.splitlines()
            )

            result.words = len(
                result.text.split()
            )

            logger.info(
                "OCR completed | file=%s | characters=%d | "
                "words=%d | elapsed=%.2fs",
                image_path.name,
                len(result.text),
                result.words,
                time.perf_counter() - started,
            )

            return result

        except Exception as exc:

            logger.exception(
                "OCR failed | file=%s | error=%s",
                image_path,
                exc,
            )

            return OCRResult.failure(
                message=str(exc)
            )

    # ==========================================================
    # Validation
    # ==========================================================

    @staticmethod
    def _validate(
        image_path: Path,
    ) -> None:

        FileValidator.validate(
            image_path
        )