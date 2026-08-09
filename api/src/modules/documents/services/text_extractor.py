"""
Enterprise Text Extraction Service

Supported formats
-----------------
- PDF      (.pdf)
- Word     (.docx)
- Text     (.txt)
- Markdown (.md)
- CSV      (.csv)
- Excel    (.xlsx)
- Images   (.png, .jpg, .jpeg, .bmp, .tif, .tiff, .webp)

Features
--------
- Native PDF text extraction
- OCR fallback for scanned PDFs
- OCR for images
- DOCX paragraph and table extraction
- CSV extraction with row-aware text
- XLSX extraction with sheet and row-aware text
- Encoding fallback for text/CSV files
- Structured metadata markers useful for RAG retrieval
- Safe temporary-file cleanup
"""

from __future__ import annotations

import csv
import logging
import tempfile
from pathlib import Path
from typing import Callable

import cv2
import fitz
from docx import Document as DocxDocument
from openpyxl import load_workbook

from src.modules.ocr.services.ocr_service import OCRService
from src.modules.ocr.services.pdf_converter import PDFConverter


logger = logging.getLogger(__name__)


class TextExtractor:
    """
    Enterprise document text extraction service.

    The service converts supported files into normalized text that can
    subsequently be cleaned, chunked, embedded, and indexed.

    The public extract() method intentionally returns str so that the
    existing document-processing pipeline remains compatible.
    """

    SUPPORTED_EXTENSIONS = {
        ".pdf",
        ".docx",
        ".txt",
        ".md",
        ".csv",
        ".xlsx",
        ".png",
        ".jpg",
        ".jpeg",
        ".bmp",
        ".tif",
        ".tiff",
        ".webp",
    }

    def __init__(self) -> None:
        self.ocr_service = OCRService()
        self.pdf_converter = PDFConverter()

    # ============================================================
    # Public API
    # ============================================================

    def extract(self, file_path: str) -> str:
        """
        Extract text from a supported document.

        Parameters
        ----------
        file_path:
            Absolute or relative path to the uploaded file.

        Returns
        -------
        str
            Normalized extracted text.

        Raises
        ------
        FileNotFoundError
            If the file does not exist.

        ValueError
            If the file type is unsupported.
        """

        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(
                f"File not found: {file_path}"
            )

        if not path.is_file():
            raise ValueError(
                f"Path is not a file: {file_path}"
            )

        extension = path.suffix.lower()

        handlers: dict[str, Callable[[Path], str]] = {
            ".pdf": self._extract_pdf,
            ".docx": self._extract_docx,
            ".txt": self._extract_text_file,
            ".md": self._extract_text_file,
            ".csv": self._extract_csv,
            ".xlsx": self._extract_xlsx,
            ".png": self._extract_image,
            ".jpg": self._extract_image,
            ".jpeg": self._extract_image,
            ".bmp": self._extract_image,
            ".tif": self._extract_image,
            ".tiff": self._extract_image,
            ".webp": self._extract_image,
        }

        handler = handlers.get(extension)

        if handler is None:
            raise ValueError(
                f"Unsupported document type: {extension or '[no extension]'}"
            )

        logger.info(
            "Starting text extraction: filename=%s extension=%s",
            path.name,
            extension,
        )

        try:
            text = handler(path)

            text = self._normalize_text(text)

            if not text:
                logger.warning(
                    "No text extracted from '%s'",
                    path.name,
                )

            logger.info(
                "Text extraction completed: filename=%s characters=%d",
                path.name,
                len(text),
            )

            return text

        except Exception:
            logger.exception(
                "Text extraction failed: filename=%s",
                path.name,
            )
            raise

    # ============================================================
    # PDF
    # ============================================================

    def _extract_pdf(self, file_path: Path) -> str:
        """
        Extract selectable text from PDF.

        If the PDF contains no usable selectable text, OCR is used
        as a fallback.

        Page markers are intentionally preserved because they can
        later be used by the chunking/citation layer.
        """

        pages: list[str] = []
        selectable_page_count = 0

        logger.info(
            "Extracting PDF text: %s",
            file_path.name,
        )

        with fitz.open(file_path) as pdf:
            total_pages = len(pdf)

            for page_index, page in enumerate(pdf, start=1):
                page_text = page.get_text("text").strip()

                if page_text:
                    selectable_page_count += 1

                    pages.append(
                        self._format_page_content(
                            page_number=page_index,
                            content=page_text,
                        )
                    )

        extracted_text = "\n\n".join(pages).strip()

        # Native extraction succeeded.
        if extracted_text:
            logger.info(
                "PDF native extraction succeeded: filename=%s pages=%d/%d",
                file_path.name,
                selectable_page_count,
                total_pages,
            )

            return extracted_text

        # OCR fallback.
        logger.info(
            "PDF contains no selectable text. Starting OCR: filename=%s",
            file_path.name,
        )

        images = self.pdf_converter.convert(file_path)

        ocr_pages: list[str] = []

        for page_index, image in enumerate(images, start=1):
            text = self._ocr_image_array(image)

            if text:
                ocr_pages.append(
                    self._format_page_content(
                        page_number=page_index,
                        content=text,
                    )
                )
            else:
                logger.warning(
                    "OCR returned no text: filename=%s page=%d",
                    file_path.name,
                    page_index,
                )

        return "\n\n".join(ocr_pages).strip()

    # ============================================================
    # DOCX
    # ============================================================

    def _extract_docx(self, file_path: Path) -> str:
        """
        Extract paragraphs and tables from a DOCX document.

        Tables are converted into readable row-oriented text so that
        the RAG pipeline can retrieve information from them.
        """

        document = DocxDocument(file_path)

        sections: list[str] = []

        # -------------------------
        # Paragraphs
        # -------------------------

        paragraphs = [
            paragraph.text.strip()
            for paragraph in document.paragraphs
            if paragraph.text and paragraph.text.strip()
        ]

        if paragraphs:
            sections.append(
                "\n".join(paragraphs)
            )

        # -------------------------
        # Tables
        # -------------------------

        for table_index, table in enumerate(
            document.tables,
            start=1,
        ):
            table_lines: list[str] = [
                f"[TABLE {table_index}]"
            ]

            for row_index, row in enumerate(
                table.rows,
                start=1,
            ):
                cells = [
                    self._clean_cell_text(cell.text)
                    for cell in row.cells
                ]

                if any(cells):
                    table_lines.append(
                        f"Row {row_index}: "
                        + " | ".join(cells)
                    )

            if len(table_lines) > 1:
                sections.append(
                    "\n".join(table_lines)
                )

        return "\n\n".join(sections)

    # ============================================================
    # TXT / Markdown
    # ============================================================

    def _extract_text_file(self, file_path: Path) -> str:
        """
        Extract UTF text with common encoding fallbacks.
        """

        encodings = (
            "utf-8",
            "utf-8-sig",
            "cp1252",
            "latin-1",
        )

        last_error: Exception | None = None

        for encoding in encodings:
            try:
                return file_path.read_text(
                    encoding=encoding,
                    errors="strict",
                )
            except UnicodeDecodeError as exc:
                last_error = exc

        if last_error:
            logger.warning(
                "Text encoding fallback used: filename=%s",
                file_path.name,
            )

        return file_path.read_text(
            encoding="utf-8",
            errors="ignore",
        )

    # ============================================================
    # CSV
    # ============================================================

    def _extract_csv(self, file_path: Path) -> str:
        """
        Extract CSV content into retrieval-friendly text.

        Example output:

        [CSV FILE]
        Filename: sample.csv

        [COLUMNS]
        game_number | length | team

        [ROW 1]
        game_number: 1
        length: 25
        team: A

        [ROW 2]
        game_number: 2
        length: 31
        team: B
        """

        logger.info(
            "Extracting CSV: %s",
            file_path.name,
        )

        rows = self._read_csv_rows(file_path)

        if not rows:
            return ""

        output: list[str] = [
            "[CSV FILE]",
            f"Filename: {file_path.name}",
            "",
        ]

        headers = rows[0]

        output.extend(
            [
                "[COLUMNS]",
                " | ".join(headers),
                "",
            ]
        )

        for row_number, row in enumerate(
            rows[1:],
            start=1,
        ):
            output.append(
                f"[ROW {row_number}]"
            )

            for column_index, header in enumerate(headers):
                value = (
                    row[column_index]
                    if column_index < len(row)
                    else ""
                )

                value = self._clean_cell_text(value)

                if value:
                    output.append(
                        f"{header}: {value}"
                    )

            output.append("")

        return "\n".join(output)

    def _read_csv_rows(
        self,
        file_path: Path,
    ) -> list[list[str]]:
        """
        Read CSV using several common encodings.
        """

        encodings = (
            "utf-8-sig",
            "utf-8",
            "cp1252",
            "latin-1",
        )

        last_error: Exception | None = None

        for encoding in encodings:
            try:
                with file_path.open(
                    "r",
                    encoding=encoding,
                    newline="",
                ) as file:
                    sample = file.read(8192)
                    file.seek(0)

                    dialect = self._detect_csv_dialect(
                        sample
                    )

                    reader = csv.reader(
                        file,
                        dialect,
                    )

                    return [
                        [
                            str(cell).strip()
                            for cell in row
                        ]
                        for row in reader
                        if any(
                            str(cell).strip()
                            for cell in row
                        )
                    ]

            except UnicodeDecodeError as exc:
                last_error = exc

        if last_error:
            raise ValueError(
                f"Unable to decode CSV file: {file_path.name}"
            ) from last_error

        return []

    @staticmethod
    def _detect_csv_dialect(
        sample: str,
    ) -> csv.Dialect:
        """
        Detect common CSV delimiters.

        Falls back to the standard comma delimiter.
        """

        try:
            return csv.Sniffer().sniff(
                sample,
                delimiters=",;\t|",
            )
        except csv.Error:
            return csv.excel

    # ============================================================
    # XLSX
    # ============================================================

    def _extract_xlsx(self, file_path: Path) -> str:
        """
        Extract Excel workbook content.

        Sheet names and row numbers are preserved so that later
        retrieval can provide useful source information.
        """

        logger.info(
            "Extracting XLSX workbook: %s",
            file_path.name,
        )

        workbook = load_workbook(
            filename=file_path,
            read_only=True,
            data_only=True,
        )

        sections: list[str] = [
            "[EXCEL WORKBOOK]",
            f"Filename: {file_path.name}",
            "",
        ]

        try:
            for worksheet in workbook.worksheets:
                sections.append(
                    f"[SHEET: {worksheet.title}]"
                )

                rows = worksheet.iter_rows(
                    values_only=True
                )

                for row_number, row in enumerate(
                    rows,
                    start=1,
                ):
                    values = [
                        self._clean_cell_text(
                            "" if value is None else str(value)
                        )
                        for value in row
                    ]

                    if not any(values):
                        continue

                    sections.append(
                        f"Row {row_number}: "
                        + " | ".join(values)
                    )

                sections.append("")

        finally:
            workbook.close()

        return "\n".join(sections)

    # ============================================================
    # Images
    # ============================================================

    def _extract_image(
        self,
        file_path: Path,
    ) -> str:
        """
        Extract text from an image using OCR.
        """

        logger.info(
            "Starting image OCR: filename=%s",
            file_path.name,
        )

        ocr_result = self.ocr_service.extract_text(
            file_path
        )

        if not ocr_result.success:
            logger.error(
                "Image OCR failed: filename=%s message=%s",
                file_path.name,
                ocr_result.message,
            )

            return ""

        text = self._normalize_text(
            ocr_result.text
        )

        logger.info(
            "Image OCR completed: filename=%s characters=%d",
            file_path.name,
            len(text),
        )

        return text

    def _ocr_image_array(
        self,
        image,
    ) -> str:
        """
        Perform OCR on an OpenCV image array.

        Temporary files are always cleaned up.
        """

        temp_path: Path | None = None

        try:
            with tempfile.NamedTemporaryFile(
                suffix=".png",
                delete=False,
            ) as temp_file:
                temp_path = Path(
                    temp_file.name
                )

            success = cv2.imwrite(
                str(temp_path),
                image,
            )

            if not success:
                logger.error(
                    "Failed to write temporary OCR image."
                )
                return ""

            ocr_result = (
                self.ocr_service.extract_text(
                    temp_path
                )
            )

            if not ocr_result.success:
                logger.warning(
                    "OCR failed for temporary image: %s",
                    ocr_result.message,
                )
                return ""

            return self._normalize_text(
                ocr_result.text
            )

        finally:
            if temp_path:
                try:
                    temp_path.unlink(
                        missing_ok=True
                    )
                except Exception:
                    logger.warning(
                        "Failed to remove temporary OCR file: %s",
                        temp_path,
                    )

    # ============================================================
    # Image Information
    # ============================================================

    def extract_image_information(
        self,
        file_path: Path,
    ) -> dict:
        """
        Extract information from an uploaded image.

        Currently returns OCR text.

        Future capabilities can include:

        - Image caption
        - Object detection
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

    # ============================================================
    # Helpers
    # ============================================================

    @staticmethod
    def _format_page_content(
        page_number: int,
        content: str,
    ) -> str:
        """
        Add a stable page marker.

        This allows downstream chunking/citation logic to identify
        the originating PDF page.
        """

        return (
            f"[PAGE {page_number}]\n"
            f"{content.strip()}"
        )

    @staticmethod
    def _clean_cell_text(
        value: str,
    ) -> str:
        """
        Normalize spreadsheet/table cell values.
        """

        return " ".join(
            str(value)
            .replace("\r", " ")
            .replace("\n", " ")
            .split()
        )

    @staticmethod
    def _normalize_text(
        text: str,
    ) -> str:
        """
        Normalize extracted text while preserving meaningful
        line boundaries.
        """

        if not text:
            return ""

        lines = []

        for line in text.replace(
            "\r\n",
            "\n",
        ).replace(
            "\r",
            "\n",
        ).split("\n"):
            cleaned = " ".join(
                line.split()
            )

            if cleaned:
                lines.append(cleaned)

        return "\n".join(lines).strip()