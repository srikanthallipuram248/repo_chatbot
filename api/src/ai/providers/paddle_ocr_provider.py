from __future__ import annotations

from pathlib import Path
from threading import Lock
from typing import Any

import cv2
import numpy as np
from paddleocr import PaddleOCR

from src.ai.providers.base_ocr_provider import BaseOCRProvider
from src.core.config import settings
from src.core.logging import get_logger
from src.modules.ocr.models.ocr_result import OCRResult

logger = get_logger(__name__)


class PaddleOCRProvider(BaseOCRProvider):
    """
    Enterprise PaddleOCR Provider

    Features
    --------
    • Singleton model loading
    • Thread-safe initialization
    • CPU/GPU support
    • Confidence filtering
    • Supports image path and numpy images
    """

    _ocr: PaddleOCR | None = None
    _lock = Lock()

    def __init__(self) -> None:
        self.language = settings.ocr.OCR_LANGUAGE

    @property
    def provider_name(self) -> str:
        return "PaddleOCR"

    # ==========================================================
    # Model Loader
    # ==========================================================

    def _get_model(self) -> PaddleOCR:
        if self.__class__._ocr is None:

            with self.__class__._lock:

                if self.__class__._ocr is None:

                    logger.info("=" * 80)
                    logger.info("Loading PaddleOCR Model...")
                    logger.info("Language : %s", self.language)
                    logger.info("Device   : CPU")
                    logger.info("=" * 80)

                    self.__class__._ocr = PaddleOCR(
                        lang=self.language,
                        device="cpu",
                        use_doc_orientation_classify=False,
                        use_doc_unwarping=False,
                        use_textline_orientation=False,
                    )

                    logger.info("PaddleOCR model loaded successfully.")

        return self.__class__._ocr

    # ==========================================================
    # Image Normalization
    # ==========================================================

    def _prepare_image(
        self,
        image: str | Path | np.ndarray,
    ) -> np.ndarray:
        """
        Convert every supported image input into a
        3-channel uint8 BGR numpy array.
        """

        if isinstance(image, (str, Path)):

            image_path = str(image)

            img = cv2.imread(
                image_path,
                cv2.IMREAD_COLOR,
            )

            if img is None:
                raise FileNotFoundError(
                    f"Unable to read image: {image_path}"
                )

            return img

        if not isinstance(image, np.ndarray):
            raise TypeError(
                f"Unsupported image type: {type(image)}"
            )

        img = image

        # bool -> uint8
        if img.dtype == np.bool_:
            img = img.astype(np.uint8) * 255

        # float -> uint8
        elif np.issubdtype(img.dtype, np.floating):
            img = np.clip(img * 255, 0, 255).astype(np.uint8)

        # grayscale
        if img.ndim == 2:
            img = cv2.cvtColor(
                img,
                cv2.COLOR_GRAY2BGR,
            )

        # grayscale with channel dimension
        elif img.ndim == 3 and img.shape[2] == 1:
            img = cv2.cvtColor(
                img,
                cv2.COLOR_GRAY2BGR,
            )

        # BGRA
        elif img.ndim == 3 and img.shape[2] == 4:
            img = cv2.cvtColor(
                img,
                cv2.COLOR_BGRA2BGR,
            )

        if img.ndim != 3 or img.shape[2] != 3:
            raise ValueError(
                f"Invalid image shape for PaddleOCR: {img.shape}"
            )

        return img

    
    
    # =========================================================
    # Validate image
    # =========================================================
    def _validate_image(
        self,
        image: np.ndarray,
    ) -> tuple[bool, str]:
        """
        Validate whether an image contains enough visual information
        to attempt OCR.

        This is intentionally conservative:
        it rejects invalid/empty images but does not decide what
        the image means. Visual interpretation belongs to the vision layer.
        """

        if image.size == 0:
            return False, "The uploaded image is empty."

        height, width = image.shape[:2]

        if height < 32 or width < 32:
            return False, "The uploaded image is too small to read reliably."

        gray = cv2.cvtColor(
            image,
            cv2.COLOR_BGR2GRAY,
        )

        # Completely uniform image.
        if float(np.std(gray)) < 2.0:
            return False, "No useful visual content was detected."

        # Extremely dark/light images are usually blank or unusable.
        mean_value = float(np.mean(gray))

        if mean_value <= 3.0 or mean_value >= 252.0:
            return False, "No useful visual content was detected."

        return True, ""

    # ==========================================================
    # OCR
    # ==========================================================

    def extract_text(
        self,
        image: str | Path | np.ndarray,
        **kwargs: Any,
    ) -> OCRResult:

        logger.info(
            "Running OCR using %s...",
            self.provider_name,
        )

        image = self._prepare_image(image)

        logger.info(
            "OCR image shape: %s dtype=%s",
            image.shape,
            image.dtype,
        )

        is_valid, validation_message = self._validate_image(image)

        if not is_valid:
            logger.warning(
                "Image validation failed: %s",
                validation_message,
            )

            return OCRResult.no_text(
                validation_message,
            )

        try:
            result = self._get_model().predict(image)

        except Exception as ex:

            logger.exception(
                "PaddleOCR extraction failed."
            )

            return OCRResult.failure(
                message=str(ex),
            )

        if not result:

            logger.warning(
                "No text detected."
            )

            return OCRResult.no_text(
                "No readable text detected."
            )

        lines: list[str] = []
        scores: list[float] = []

        for page in result:

            rec_texts = page.get(
                "rec_texts",
                [],
            )

            rec_scores = page.get(
                "rec_scores",
                [],
            )

            for text, score in zip(
                rec_texts,
                rec_scores,
            ):

                if (
                    score
                    < settings.ocr.OCR_MIN_CONFIDENCE
                ):
                    continue

                text = text.strip()

                if text:
                    lines.append(text)
                    scores.append(score)

        average_confidence = (
            sum(scores) / len(scores)
            if scores
            else 0.0
        )

        if not lines:
            logger.warning("OCR completed but no text passed the confidence threshold.")

            return OCRResult.no_text(
                "No readable text detected after confidence filtering."
            )

        logger.info("=" * 80)
        logger.info("OCR completed successfully.")
        logger.info("Detected Lines : %d", len(lines))
        logger.info("=" * 80)

        return OCRResult.success_result(
            text="\n".join(lines),
            confidence=average_confidence,
            provider=self.provider_name,
        )

    # ==========================================================
    # Supported Files
    # ==========================================================

    def is_supported(
        self,
        file_path: str | Path,
    ) -> bool:

        suffix = Path(file_path).suffix.lower()

        supported_extensions = {
            f".{extension.strip().lower()}"
            for extension in settings.ocr.OCR_SUPPORTED_IMAGE_TYPES.split(",")
        }

        return suffix in supported_extensions