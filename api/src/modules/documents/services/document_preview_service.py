from __future__ import annotations

import csv
import html
import json
from pathlib import Path

import mammoth
from openpyxl import load_workbook
from pptx import Presentation


class DocumentPreviewService:
    """
    Generates browser-friendly previews for supported document types.
    """

    @staticmethod
    def generate_preview(
        file_path: str,
    ) -> tuple[str, str]:

        path = Path(file_path)

        extension = path.suffix.lower()

        # =====================================================
        # PDF
        # =====================================================

        if extension == ".pdf":
            return file_path, "application/pdf"

        # =====================================================
        # Images
        # =====================================================

        if extension in {
            ".png",
            ".jpg",
            ".jpeg",
            ".gif",
            ".bmp",
            ".webp",
        }:
            return file_path, "image"

        # =====================================================
        # Plain Text
        # =====================================================

        if extension in {
            ".txt",
            ".log",
        }:
            text = path.read_text(
                encoding="utf-8",
                errors="ignore",
            )

            html_content = f"""
            <html>
            <body style="font-family:Arial;padding:24px;">
            <pre style="white-space:pre-wrap;">
            {html.escape(text)}
            </pre>
            </body>
            </html>
            """

            return html_content, "text/html"

        # =====================================================
        # Markdown
        # =====================================================

        if extension == ".md":

            text = path.read_text(
                encoding="utf-8",
                errors="ignore",
            )

            html_content = f"""
            <html>
            <body style="font-family:Arial;padding:24px;">
            <pre style="white-space:pre-wrap;">
            {html.escape(text)}
            </pre>
            </body>
            </html>
            """

            return html_content, "text/html"

        # =====================================================
        # JSON
        # =====================================================

        if extension == ".json":

            with open(
                path,
                encoding="utf-8",
            ) as f:
                data = json.load(f)

            formatted = json.dumps(
                data,
                indent=4,
            )

            html_content = f"""
            <html>
            <body style="font-family:Consolas;padding:24px;">
            <pre>
            {html.escape(formatted)}
            </pre>
            </body>
            </html>
            """

            return html_content, "text/html"

        # =====================================================
        # CSV
        # =====================================================

        if extension == ".csv":

            html_content = """
            <html>
            <body style="font-family:Arial;padding:24px;">
            <table border="1" cellpadding="6" cellspacing="0">
            """

            with open(
                path,
                newline="",
                encoding="utf-8",
                errors="ignore",
            ) as file:

                reader = csv.reader(file)

                for row in reader:

                    html_content += "<tr>"

                    for cell in row:

                        html_content += (
                            f"<td>{html.escape(str(cell))}</td>"
                        )

                    html_content += "</tr>"

            html_content += """
            </table>
            </body>
            </html>
            """

            return html_content, "text/html"

        # =====================================================
        # Word
        # =====================================================

        if extension == ".docx":

            with open(path, "rb") as file:

                result = mammoth.convert_to_html(file)

            html_content = f"""
            <html>
            <body style="font-family:Arial;padding:24px;">
            {result.value}
            </body>
            </html>
            """

            return html_content, "text/html"

        # =====================================================
        # Excel
        # =====================================================

        if extension == ".xlsx":

            workbook = load_workbook(
                filename=path,
                data_only=True,
            )

            html_content = """
            <html>
            <body style="font-family:Arial;padding:24px;">
            """

            for sheet in workbook.worksheets:

                html_content += (
                    f"<h2>{html.escape(sheet.title)}</h2>"
                )

                html_content += """
                <table border="1"
                       cellpadding="6"
                       cellspacing="0"
                       style="border-collapse:collapse;margin-bottom:24px;">
                """

                for row in sheet.iter_rows(
                    values_only=True,
                ):

                    html_content += "<tr>"

                    for cell in row:

                        html_content += (
                            f"<td>{html.escape(str(cell or ''))}</td>"
                        )

                    html_content += "</tr>"

                html_content += "</table>"

            html_content += "</body></html>"

            return html_content, "text/html"

        # =====================================================
        # PowerPoint
        # =====================================================

        if extension == ".pptx":

            presentation = Presentation(path)

            html_content = """
            <html>
            <body style="font-family:Arial;padding:24px;">
            """

            for index, slide in enumerate(
                presentation.slides,
                start=1,
            ):

                html_content += (
                    f"<h2>Slide {index}</h2>"
                )

                html_content += """
                <div style="
                    border:1px solid #ddd;
                    padding:16px;
                    margin-bottom:24px;
                    border-radius:8px;">
                """

                for shape in slide.shapes:

                    if hasattr(shape, "text"):

                        text = shape.text.strip()

                        if text:

                            html_content += (
                                f"<p>{html.escape(text)}</p>"
                            )

                html_content += "</div>"

            html_content += "</body></html>"

            return html_content, "text/html"

        # =====================================================
        # Unsupported
        # =====================================================

        return (
            """
            <html>
            <body style="font-family:Arial;padding:40px;">
            <h2>Preview not supported.</h2>
            <p>This document type cannot be previewed.</p>
            </body>
            </html>
            """,
            "text/html",
        )