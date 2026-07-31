from __future__ import annotations

from pathlib import Path

import fitz
import numpy as np

from src.core.logging import get_logger

logger = get_logger(__name__)


class PDFConverter:
    """
    Converts PDF pages into OpenCV images.

    This utility is used for scanned PDFs where text
    extraction requires OCR.
    """

    def convert(
        self,
        pdf_path: str | Path,
        dpi: int = 300,
    ) -> list[np.ndarray]:
        """
        Convert every page of a PDF into images.

        Parameters
        ----------
        pdf_path:
            PDF file path.

        dpi:
            Rendering DPI.

        Returns
        -------
        list[np.ndarray]
            List of OpenCV images.
        """

        pdf_path = Path(pdf_path)

        if not pdf_path.exists():
            raise FileNotFoundError(pdf_path)

        logger.info(
            "Converting PDF to images: %s",
            pdf_path.name,
        )

        images: list[np.ndarray] = []

        document = fitz.open(pdf_path)

        try:

            zoom = dpi / 72
            matrix = fitz.Matrix(
                zoom,
                zoom,
            )

            for page in document:

                pixmap = page.get_pixmap(
                    matrix=matrix,
                    alpha=False,
                )

                image = np.frombuffer(
                    pixmap.samples,
                    dtype=np.uint8,
                )

                image = image.reshape(
                    pixmap.height,
                    pixmap.width,
                    pixmap.n,
                )

                if pixmap.n == 4:
                    image = image[:, :, :3]

                image = image[:, :, ::-1]

                images.append(image)

        finally:
            document.close()

        logger.info(
            "Converted %d PDF pages.",
            len(images),
        )

        return images