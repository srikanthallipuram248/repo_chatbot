from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np


class ImageUtils:
    """
    Utility methods for loading, saving and manipulating images.
    """

    @staticmethod
    def load_image(
        image: str | Path,
    ) -> np.ndarray:
        """
        Load an image from disk.

        Raises
        ------
        ValueError
            If the image cannot be loaded.
        """

        image = cv2.imread(str(image))

        if image is None:
            raise ValueError(
                "Unable to load image."
            )

        return image

    @staticmethod
    def save_image(
        image: np.ndarray,
        output_path: str | Path,
    ) -> None:
        """
        Save image to disk.
        """

        cv2.imwrite(
            str(output_path),
            image,
        )

    @staticmethod
    def resize(
        image: np.ndarray,
        width: int | None = None,
        height: int | None = None,
    ) -> np.ndarray:
        """
        Resize while preserving aspect ratio.
        """

        if width is None and height is None:
            return image

        h, w = image.shape[:2]

        if width is not None:
            ratio = width / w
            height = int(h * ratio)

        else:
            ratio = height / h
            width = int(w * ratio)

        return cv2.resize(
            image,
            (width, height),
            interpolation=cv2.INTER_AREA,
        )

    @staticmethod
    def grayscale(
        image: np.ndarray,
    ) -> np.ndarray:
        """
        Convert image to grayscale.
        """

        return cv2.cvtColor(
            image,
            cv2.COLOR_BGR2GRAY,
        )

    @staticmethod
    def rotate(
        image: np.ndarray,
        angle: float,
    ) -> np.ndarray:
        """
        Rotate image.
        """

        h, w = image.shape[:2]

        matrix = cv2.getRotationMatrix2D(
            (w / 2, h / 2),
            angle,
            1.0,
        )

        return cv2.warpAffine(
            image,
            matrix,
            (w, h),
        )

    @staticmethod
    def image_size(
        image: np.ndarray,
    ) -> tuple[int, int]:
        """
        Return (width, height).
        """

        h, w = image.shape[:2]

        return w, h

    @staticmethod
    def image_shape(
        image: np.ndarray,
    ) -> tuple[int, ...]:
        """
        Return numpy shape.
        """

        return image.shape

    @staticmethod
    def is_color(
        image: np.ndarray,
    ) -> bool:
        """
        Determine whether the image is RGB/BGR.
        """

        return len(image.shape) == 3

    @staticmethod
    def is_grayscale(
        image: np.ndarray,
    ) -> bool:
        """
        Determine whether the image is grayscale.
        """

        return len(image.shape) == 2

    @staticmethod
    def copy(
        image: np.ndarray,
    ) -> np.ndarray:
        """
        Return a deep copy.
        """

        return image.copy()