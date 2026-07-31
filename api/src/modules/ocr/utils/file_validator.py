from __future__ import annotations

from pathlib import Path

import cv2

from src.core.config import settings


class FileValidator:
    """
    Utility class for validating OCR input files.
    """

    @staticmethod
    def validate(
        file_path: str | Path,
    ) -> None:
        """
        Validate an OCR input file.

        Raises
        ------
        FileNotFoundError
            If the file does not exist.

        ValueError
            If the file is invalid.
        """

        path = Path(file_path)

        FileValidator._validate_exists(path)
        FileValidator._validate_not_empty(path)
        FileValidator._validate_extension(path)
        FileValidator._validate_size(path)
        FileValidator._validate_image(path)

    @staticmethod
    def _validate_exists(
        path: Path,
    ) -> None:

        if not path.exists():
            raise FileNotFoundError(
                f"File not found: {path}"
            )

    @staticmethod
    def _validate_not_empty(
        path: Path,
    ) -> None:

        if path.stat().st_size == 0:
            raise ValueError(
                "Uploaded file is empty."
            )

    @staticmethod
    def _validate_extension(
        path: Path,
    ) -> None:

        supported = {
            f".{ext.strip().lower()}"
            for ext in settings.ocr.OCR_SUPPORTED_IMAGE_TYPES.split(",")
        }

        if path.suffix.lower() not in supported:
            raise ValueError(
                f"Unsupported file type: {path.suffix}"
            )

    @staticmethod
    def _validate_size(
        path: Path,
    ) -> None:

        max_size = settings.upload.MAX_FILE_SIZE_MB * 1024 * 1024

        if path.stat().st_size > max_size:
            raise ValueError(
                f"File exceeds {settings.upload.MAX_FILE_SIZE_MB} MB."
            )

    @staticmethod
    def _validate_image(
        path: Path,
    ) -> None:

        image = cv2.imread(str(path))

        if image is None:
            raise ValueError(
                "Invalid or corrupted image."
            )