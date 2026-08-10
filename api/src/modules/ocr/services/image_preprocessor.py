from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np

from src.core.config import settings
from src.core.logging import get_logger
from src.modules.ocr.utils.image_utils import ImageUtils

logger = get_logger(__name__)


class ImagePreprocessor:
    """
    Image preprocessing service for OCR.

    Pipeline
    --------
    Load Image
        ↓
    Resize
        ↓
    Grayscale
        ↓
    Denoise
        ↓
    Adaptive Threshold
        ↓
    Sharpen
    """

    def preprocess(
        self,
        image_path: str | Path,
    ) -> np.ndarray:
        """
        Prepare an uploaded image for OCR.

        Important:
        This preprocessing is OCR-specific. It must preserve the
        original image whenever possible because visual/image
        understanding may need colors, layout, charts, diagrams,
        UI elements, and spatial relationships.
        """

        logger.info(
            "Starting image preprocessing: %s",
            image_path,
        )

        image = ImageUtils.load_image(image_path)

        if image is None or image.size == 0:
            raise ValueError(
                "Unable to load a valid image."
            )

        # For generic image understanding, preserve the original
        # image unless OCR preprocessing is explicitly enabled.
        if not settings.ocr.OCR_ENABLE_PREPROCESSING:
            logger.info(
                "OCR preprocessing disabled. Returning original image."
            )
            return image

        image = self._resize(image)

        # Only perform OCR transformations after resizing.
        # The original image should still be retained by the
        # document/image processing layer for vision analysis.
        image = self._grayscale(image)
        image = self._denoise(image)
        image = self._threshold(image)
        image = self._sharpen(image)

        logger.info(
            "OCR preprocessing completed."
        )

        return image

    def _resize(
        self,
        image: np.ndarray,
    ) -> np.ndarray:
        """
        Resize image while maintaining aspect ratio.
        """

        width, _ = ImageUtils.image_size(image)

        if width >= settings.ocr.OCR_MIN_WIDTH:
            return image

        logger.debug(
            "Resizing image to minimum width: %d",
            settings.ocr.OCR_MIN_WIDTH,
        )

        return ImageUtils.resize(
            image=image,
            width=settings.ocr.OCR_MIN_WIDTH,
        )

    def _grayscale(
        self,
        image: np.ndarray,
    ) -> np.ndarray:
        """
        Convert image to grayscale.
        """

        return ImageUtils.grayscale(image)

    def _denoise(
        self,
        image: np.ndarray,
    ) -> np.ndarray:
        """
        Remove image noise.
        """

        return cv2.fastNlMeansDenoising(
            image,
            h=10,
            templateWindowSize=7,
            searchWindowSize=21,
        )

    def _threshold(
        self,
        image: np.ndarray,
    ) -> np.ndarray:
        """
        Apply adaptive thresholding.
        """

        return cv2.adaptiveThreshold(
            image,
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            31,
            11,
        )

    def _sharpen(
        self,
        image: np.ndarray,
    ) -> np.ndarray:
        """
        Sharpen image for better OCR accuracy.
        """

        kernel = np.array(
            [
                [0, -1, 0],
                [-1, 5, -1],
                [0, -1, 0],
            ],
            dtype=np.float32,
        )

        return cv2.filter2D(
            src=image,
            ddepth=-1,
            kernel=kernel,
        )
    
    
    def load_original(
        self,
        image_path: str | Path,
    ) -> np.ndarray:
        """
        Load the original image without OCR transformations.

        This image must be used by the future vision/image-analysis
        layer so that colors, layout, charts, diagrams, UI elements,
        and spatial relationships are preserved.
        """

        logger.info(
            "Loading original image: %s",
            image_path,
        )

        image = ImageUtils.load_image(image_path)

        if image is None or image.size == 0:
            raise ValueError(
                "Unable to load a valid image."
            )

        return image

    
    def prepare_for_ocr(
        self,
        image_path: str | Path,
    ) -> np.ndarray:
        """
        Return an OCR-optimized version of the image.
        """

        image = self.load_original(image_path)

        if not settings.ocr.OCR_ENABLE_PREPROCESSING:
            return image

        image = self._resize(image)
        image = self._grayscale(image)
        image = self._denoise(image)
        image = self._threshold(image)
        image = self._sharpen(image)

        return image