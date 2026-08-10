from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np


class ImageUtils:
    """
    Generic utility methods for loading, saving, validating,
    resizing, and manipulating user-uploaded images.

    These utilities must preserve the original visual information
    whenever possible because images may later be processed by:

        - OCR
        - Vision/image understanding
        - Chart analysis
        - Table extraction
        - Error screenshot analysis
        - Code screenshot analysis
        - Diagram analysis
        - UI analysis
    """

    # ==========================================================
    # Loading
    # ==========================================================

    @staticmethod
    def load_image(
        image: str | Path,
    ) -> np.ndarray:
        """
        Load an image from disk.

        The original color image is preserved.

        Raises
        ------
        ValueError
            If the image cannot be loaded or is invalid.
        """

        image_path = Path(image)

        if not image_path.exists():
            raise ValueError(
                f"Image file does not exist: {image_path}"
            )

        if not image_path.is_file():
            raise ValueError(
                f"Image path is not a file: {image_path}"
            )

        loaded = cv2.imread(
            str(image_path),
            cv2.IMREAD_COLOR,
        )

        if loaded is None:
            raise ValueError(
                f"Unable to load image: {image_path}"
            )

        if loaded.size == 0:
            raise ValueError(
                f"Image contains no data: {image_path}"
            )

        return loaded

    # ==========================================================
    # Saving
    # ==========================================================

    @staticmethod
    def save_image(
        image: np.ndarray,
        output_path: str | Path,
    ) -> None:
        """
        Save an image to disk.
        """

        if image is None or image.size == 0:
            raise ValueError(
                "Cannot save an empty image."
            )

        output_path = Path(output_path)

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        success = cv2.imwrite(
            str(output_path),
            image,
        )

        if not success:
            raise ValueError(
                f"Unable to save image: {output_path}"
            )

    # ==========================================================
    # Resize
    # ==========================================================

    @staticmethod
    def resize(
        image: np.ndarray,
        width: int | None = None,
        height: int | None = None,
    ) -> np.ndarray:
        """
        Resize an image while preserving aspect ratio.

        If both width and height are supplied, width is used
        as the primary dimension to preserve aspect ratio.
        """

        ImageUtils.validate_array(image)

        if width is None and height is None:
            return image

        if width is not None and width <= 0:
            raise ValueError(
                "Width must be greater than zero."
            )

        if height is not None and height <= 0:
            raise ValueError(
                "Height must be greater than zero."
            )

        current_height, current_width = image.shape[:2]

        if width is not None:
            ratio = width / current_width
            target_height = max(
                1,
                int(current_height * ratio),
            )

            target_width = width

        else:
            ratio = height / current_height
            target_width = max(
                1,
                int(current_width * ratio),
            )

            target_height = height

        return cv2.resize(
            image,
            (target_width, target_height),
            interpolation=(
                cv2.INTER_AREA
                if ratio < 1
                else cv2.INTER_CUBIC
            ),
        )

    # ==========================================================
    # Color conversion
    # ==========================================================

    @staticmethod
    def grayscale(
        image: np.ndarray,
    ) -> np.ndarray:
        """
        Convert an image to grayscale.
        """

        ImageUtils.validate_array(image)

        if ImageUtils.is_grayscale(image):
            return image.copy()

        if image.shape[2] == 4:
            return cv2.cvtColor(
                image,
                cv2.COLOR_BGRA2GRAY,
            )

        return cv2.cvtColor(
            image,
            cv2.COLOR_BGR2GRAY,
        )

    @staticmethod
    def to_rgb(
        image: np.ndarray,
    ) -> np.ndarray:
        """
        Convert an OpenCV BGR/BGRA image to RGB.

        Useful for vision models that expect RGB input.
        """

        ImageUtils.validate_array(image)

        if ImageUtils.is_grayscale(image):
            return cv2.cvtColor(
                image,
                cv2.COLOR_GRAY2RGB,
            )

        if image.shape[2] == 4:
            return cv2.cvtColor(
                image,
                cv2.COLOR_BGRA2RGB,
            )

        return cv2.cvtColor(
            image,
            cv2.COLOR_BGR2RGB,
        )

    # ==========================================================
    # Rotation
    # ==========================================================

    @staticmethod
    def rotate(
        image: np.ndarray,
        angle: float,
    ) -> np.ndarray:
        """
        Rotate an image around its center.
        """

        ImageUtils.validate_array(image)

        if not np.isfinite(angle):
            raise ValueError(
                "Rotation angle must be finite."
            )

        height, width = image.shape[:2]

        matrix = cv2.getRotationMatrix2D(
            (width / 2, height / 2),
            angle,
            1.0,
        )

        return cv2.warpAffine(
            image,
            matrix,
            (width, height),
            flags=cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_REPLICATE,
        )

    # ==========================================================
    # Dimensions
    # ==========================================================

    @staticmethod
    def image_size(
        image: np.ndarray,
    ) -> tuple[int, int]:
        """
        Return:

            (width, height)
        """

        ImageUtils.validate_array(image)

        height, width = image.shape[:2]

        return width, height

    @staticmethod
    def image_shape(
        image: np.ndarray,
    ) -> tuple[int, ...]:
        """
        Return the numpy image shape.
        """

        ImageUtils.validate_array(image)

        return image.shape

    # ==========================================================
    # Image type
    # ==========================================================

    @staticmethod
    def is_color(
        image: np.ndarray,
    ) -> bool:
        """
        Return True when the image contains color channels.
        """

        ImageUtils.validate_array(image)

        return (
            image.ndim == 3
            and image.shape[2] in (3, 4)
        )

    @staticmethod
    def is_grayscale(
        image: np.ndarray,
    ) -> bool:
        """
        Return True when the image is grayscale.
        """

        ImageUtils.validate_array(image)

        return image.ndim == 2 or (
            image.ndim == 3
            and image.shape[2] == 1
        )

    # ==========================================================
    # Content validation
    # ==========================================================

    @staticmethod
    def is_empty(
        image: np.ndarray,
    ) -> bool:
        """
        Determine whether an image contains no usable pixel data.
        """

        if image is None:
            return True

        if not isinstance(image, np.ndarray):
            return True

        return image.size == 0

    @staticmethod
    def is_nearly_blank(
        image: np.ndarray,
        *,
        minimum_std: float = 2.0,
        dark_threshold: float = 3.0,
        bright_threshold: float = 252.0,
    ) -> bool:
        """
        Detect images that are effectively blank.

        This is deliberately conservative. It is not intended
        to determine whether an image contains meaningful semantic
        content. Vision analysis will handle that later.
        """

        ImageUtils.validate_array(image)

        gray = ImageUtils.grayscale(image)

        standard_deviation = float(
            np.std(gray)
        )

        if standard_deviation < minimum_std:
            return True

        mean_value = float(
            np.mean(gray)
        )

        if (
            mean_value <= dark_threshold
            or mean_value >= bright_threshold
        ):
            return True

        return False

    # ==========================================================
    # Validation
    # ==========================================================

    @staticmethod
    def validate_array(
        image: np.ndarray,
    ) -> None:
        """
        Validate a numpy image array.
        """

        if image is None:
            raise ValueError(
                "Image is None."
            )

        if not isinstance(
            image,
            np.ndarray,
        ):
            raise TypeError(
                f"Expected numpy.ndarray, got {type(image)}"
            )

        if image.size == 0:
            raise ValueError(
                "Image contains no pixel data."
            )

        if image.ndim not in (2, 3):
            raise ValueError(
                f"Unsupported image dimensions: {image.shape}"
            )

        if image.ndim == 3 and image.shape[2] not in (
            1,
            3,
            4,
        ):
            raise ValueError(
                f"Unsupported image channels: {image.shape}"
            )

    # ==========================================================
    # Copy
    # ==========================================================

    @staticmethod
    def copy(
        image: np.ndarray,
    ) -> np.ndarray:
        """
        Return a deep copy of the image.
        """

        ImageUtils.validate_array(image)

        return image.copy()