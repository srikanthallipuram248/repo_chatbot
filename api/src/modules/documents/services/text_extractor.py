"""
Enterprise Text Extraction Service

Supported Formats
-----------------
- PDF (.pdf)
- Word (.docx)
- Text (.txt)
- Markdown (.md)
- Images (.png, .jpg, .jpeg, .bmp, .tif, .tiff, .webp)

Features
--------
- Native PDF text extraction
- OCR fallback for scanned PDFs
- OCR for images
"""

from __future__ import annotations

import logging
from pathlib import Path
import tempfile

import cv2
from typing import Callable

import fitz
from docx import Document as DocxDocument

from src.modules.ocr.services.ocr_service import OCRService
from src.modules.ocr.services.pdf_converter import PDFConverter

logger = logging.getLogger(__name__)


class TextExtractor:
    """
    Extract text from supported document formats.

    Automatically falls back to OCR when required.
    """

    def __init__(self) -> None:

        self.ocr_service = OCRService()

        self.pdf_converter = PDFConverter()

    def extract(
        self,
        file_path: str,
    ) -> str:
        """
        Extract text from a supported document.
        """

        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(
                f"File not found: {file_path}"
            )

        handlers: dict[
            str,
            Callable[[Path], str],
        ] = {
            ".pdf": self._extract_pdf,
            ".docx": self._extract_docx,
            ".txt": self._extract_text_file,
            ".md": self._extract_text_file,
            ".png": self._extract_image,
            ".jpg": self._extract_image,
            ".jpeg": self._extract_image,
            ".bmp": self._extract_image,
            ".tif": self._extract_image,
            ".tiff": self._extract_image,
            ".webp": self._extract_image,
        }

        handler = handlers.get(
            path.suffix.lower()
        )

        if handler is None:
            raise ValueError(
                f"Unsupported document type: {path.suffix}"
            )

        logger.info(
            "Extracting text from '%s'",
            path.name,
        )

        try:

            text = handler(path).strip()

            if not text:

                logger.warning(
                    "No text extracted from '%s'",
                    path.name,
                )

            logger.info(
                "Successfully extracted %d characters from '%s'",
                len(text),
                path.name,
            )

            return text

        except Exception:

            logger.exception(
                "Failed to extract text from '%s'",
                path.name,
            )

            raise
    
    # =============================
    # Image
    # ============================
    def _ocr_image_array(
        self,
        image,
    ) -> str:
        """
        Perform OCR on an OpenCV image array.
        """

        with tempfile.NamedTemporaryFile(
            suffix=".png",
            delete=False,
        ) as temp_file:

            cv2.imwrite(
                temp_file.name,
                image,
            )

            ocr_result = self.ocr_service.extract_text(
                temp_file.name
            )

        if not ocr_result.success:
            return ""

        return ocr_result.text

    # ======================================================
    # PDF
    # ======================================================

    def _extract_pdf(
        self,
        file_path: Path,
    ) -> str:
        """
        Extract text from a PDF.

        If no selectable text exists,
        automatically performs OCR.
        """

        pages: list[str] = []

        with fitz.open(file_path) as pdf:

            for page in pdf:

                page_text = page.get_text(
                    "text"
                ).strip()

                if page_text:
                    pages.append(page_text)

        extracted_text = "\n\n".join(
            pages
        ).strip()

        if extracted_text:

            logger.info(
                "Extracted selectable text from PDF."
            )

            return extracted_text

        logger.info(
            "No selectable text found. Running OCR on PDF."
        )

        images = self.pdf_converter.convert(
            file_path
        )

        ocr_pages: list[str] = []

        for image in images:

            text = self._ocr_image_array(
                image
            )

            if text:
                ocr_pages.append(text)
            else:
                logger.warning(
                    "OCR returned no text for PDF page."
                )

        return "\n\n".join(ocr_pages)

    # ======================================================
    # DOCX
    # ======================================================

    def _extract_docx(
        self,
        file_path: Path,
    ) -> str:

        document = DocxDocument(file_path)

        paragraphs = [
            paragraph.text.strip()
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        ]

        return "\n".join(paragraphs)

    # ======================================================
    # TXT / Markdown
    # ======================================================

    def _extract_text_file(
        self,
        file_path: Path,
    ) -> str:

        return file_path.read_text(
            encoding="utf-8",
            errors="ignore",
        )

    # ======================================================
    # Images
    # ======================================================

    def _extract_image(
        self,
        file_path: Path,
    ) -> str:
        """
        OCR image extraction.
        """

        ocr_result = self.ocr_service.extract_text(
            file_path
        )

        if not ocr_result.success:

            logger.error(
                "OCR failed: %s",
                ocr_result.message,
            )

            return ""

        logger.info(
            "Extracted %d characters from image.",
            len(ocr_result.text),
        )

        return ocr_result.text.strip()

    def extract_image_information(
        self,
        file_path: Path,
    ) -> dict:
        """
        Extract information from an uploaded image.

        Currently returns OCR text.

        Later this method will also return:

        - Image caption
        - Objects
        - Scene description
        - Visual embeddings
        """

        text = self._extract_image(
            file_path
        )

        return {
            "ocr_text": text,
            "caption": "",
            "objects": [],
            "image_summary": "",
        }