from __future__ import annotations

from pathlib import Path

import cv2

from src.core.config import settings


class FileValidator:
    """
    Generic validator for user-uploaded image files.

    Validation covers:
        - existence
        - regular file
        - non-empty file
        - supported image format
        - maximum upload size
        - readable/corrupted image
        - basic image dimensions
    """

    @staticmethod
    def validate(
        file_path: str | Path,
    ) -> None:
        """
        Validate an uploaded image before OCR/vision processing.
        """

        path = Path(file_path)

        FileValidator._validate_exists(path)
        FileValidator._validate_regular_file(path)
        FileValidator._validate_not_empty(path)
        FileValidator._validate_extension(path)
        FileValidator._validate_size(path)
        FileValidator._validate_image(path)

    # ==========================================================
    # Existence
    # ==========================================================

    @staticmethod
    def _validate_exists(
        path: Path,
    ) -> None:

        if not path.exists():
            raise FileNotFoundError(
                f"Image file not found: {path}"
            )

    @staticmethod
    def _validate_regular_file(
        path: Path,
    ) -> None:

        if not path.is_file():
            raise ValueError(
                f"Uploaded image is not a file: {path}"
            )

    # ==========================================================
    # File content
    # ==========================================================

    @staticmethod
    def _validate_not_empty(
        path: Path,
    ) -> None:

        if path.stat().st_size <= 0:
            raise ValueError(
                "Uploaded image file is empty."
            )

    # ==========================================================
    # Extension
    # ==========================================================

    @staticmethod
    def _validate_extension(
        path: Path,
    ) -> None:

        configured_types = (
            settings.ocr.OCR_SUPPORTED_IMAGE_TYPES
            or ""
        )

        supported = {
            f".{extension.strip().lower().lstrip('.')}"
            for extension in configured_types.split(",")
            if extension.strip()
        }

        if not supported:
            raise ValueError(
                "No supported image types are configured."
            )

        if path.suffix.lower() not in supported:
            supported_types = ", ".join(
                sorted(supported)
            )

            raise ValueError(
                f"Unsupported image type: {path.suffix or 'unknown'}. "
                f"Supported types: {supported_types}"
            )

    # ==========================================================
    # File size
    # ==========================================================

    @staticmethod
    def _validate_size(
        path: Path,
    ) -> None:

        max_size_mb = (
            settings.upload.MAX_FILE_SIZE_MB
        )

        if max_size_mb <= 0:
            raise ValueError(
                "Maximum upload size is not configured correctly."
            )

        max_size = (
            max_size_mb
            * 1024
            * 1024
        )

        file_size = path.stat().st_size

        if file_size > max_size:
            raise ValueError(
                f"Image exceeds the maximum allowed size "
                f"of {max_size_mb} MB."
            )

    # ==========================================================
    # Image validity
    # ==========================================================

    @staticmethod
    def _validate_image(
        path: Path,
    ) -> None:

        image = cv2.imread(
            str(path),
            cv2.IMREAD_UNCHANGED,
        )

        if image is None:
            raise ValueError(
                "Invalid or corrupted image. "
                "Please upload a valid image file."
            )

        if image.size == 0:
            raise ValueError(
                "The uploaded image contains no pixel data."
            )

        if image.ndim not in (2, 3):
            raise ValueError(
                "Unsupported image structure."
            )

        if image.ndim == 3:
            channels = image.shape[2]

            if channels not in (1, 3, 4):
                raise ValueError(
                    "Unsupported image channel format."
                )

        FileValidator._validate_dimensions(
            image,
        )

    # ==========================================================
    # Dimensions
    # ==========================================================

    @staticmethod
    def _validate_dimensions(
        image,
    ) -> None:

        height, width = image.shape[:2]

        if width < 16 or height < 16:
            raise ValueError(
                "Image is too small to process reliably. "
                "Please upload a larger image."
            )

    # ==========================================================
    # Public helpers
    # ==========================================================

    @staticmethod
    def is_valid(
        file_path: str | Path,
    ) -> bool:
        """
        Return True when the image passes validation.

        This helper does not raise validation errors.
        """

        try:
            FileValidator.validate(file_path)
            return True

        except (FileNotFoundError, ValueError, OSError):
            return False