from __future__ import annotations

import time
from pathlib import Path

from src.ai.providers.base_ocr_provider import BaseOCRProvider
from src.ai.providers.provider_factory import ProviderFactory
from src.core.logging import get_logger
from src.modules.ocr.services.image_preprocessor import ImagePreprocessor
from src.modules.ocr.services.text_postprocessor import TextPostprocessor
from src.modules.ocr.utils.file_validator import FileValidator
from src.modules.ocr.models.ocr_result import OCRResult

logger = get_logger(__name__)


class OCRService:
    """
    OCR Service

    Pipeline

        File
          ↓
    File Validation
          ↓
    Image Preprocessing
          ↓
      OCR Provider
          ↓
    Text Postprocessing
          ↓
       Clean Text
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

    def extract_text(
        self,
        image_path: str | Path,
    ) -> OCRResult:
        """
        Extract text from an image.

        Parameters
        ----------
        image_path:
            Path to the image.

        Returns
        -------
        str
            Cleaned OCR text.
        """

        start_time = time.perf_counter()

        image_path = Path(image_path)

        logger.info("=" * 80)
        logger.info("OCR PIPELINE STARTED")
        logger.info("Input File : %s", image_path)
        logger.info("=" * 80)

        try:

            # ======================================================
            # Validate File
            # ======================================================

            FileValidator.validate(image_path)

            logger.info("✓ File validation completed")

            # ======================================================
            # Preprocess Image
            # ======================================================

            processed_image = self._preprocessor.preprocess(
                image_path
            )

            logger.info("✓ Image preprocessing completed")

            # ======================================================
            # OCR Extraction
            # ======================================================

            ocr_result = self._provider.extract_text(
                processed_image
            )

            if not ocr_result.success:

                logger.error(
                    "OCR failed: %s",
                    ocr_result.message,
                )

                return ocr_result

            logger.info("=" * 80)
            logger.info("RAW OCR OUTPUT")
            logger.info("=" * 80)

            if ocr_result.has_text:
                logger.info("\n%s", ocr_result.text)
            else:
                logger.warning(ocr_result.message)

            logger.info("=" * 80)

            # ======================================================
            # Text Cleaning
            # ======================================================

            cleaned_text = self._postprocessor.clean(
                ocr_result.text
            )

            ocr_result.text = cleaned_text
            ocr_result.lines = len(cleaned_text.splitlines())
            ocr_result.words = len(cleaned_text.split())

            logger.info("=" * 80)
            logger.info("CLEANED OCR OUTPUT")
            logger.info("=" * 80)

            if cleaned_text.strip():
                logger.info("\n%s", cleaned_text)
            else:
                logger.warning("Cleaned OCR text is empty.")

            logger.info("=" * 80)

            elapsed = time.perf_counter() - start_time

            logger.info("OCR completed successfully.")
            logger.info("Characters extracted : %d", len(cleaned_text))
            logger.info("Execution Time       : %.2f seconds", elapsed)
            logger.info("Processed File       : %s", image_path.name)
            logger.info("=" * 80)

            return ocr_result

        except Exception as exc:

            logger.exception(
                "OCR failed for '%s'. Error: %s",
                image_path,
                exc,
            )

            return OCRResult.failure(
                message=str(exc),
            )