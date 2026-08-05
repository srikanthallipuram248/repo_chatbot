from __future__ import annotations

from pathlib import Path

import mammoth
from openpyxl import load_workbook
from pptx import Presentation


class DocumentPreviewService:
    """
    Converts supported documents into HTML for browser preview.
    """

    @staticmethod
    def generate_preview(file_path: str) -> tuple[str, str]:
        """
        Returns:
            (content, content_type)
        """

        path = Path(file_path)

        extension = path.suffix.lower()

        if extension == ".pdf":
            return file_path, "application/pdf"

        if extension in {
            ".png",
            ".jpg",
            ".jpeg",
            ".gif",
            ".webp",
        }:
            return file_path, "image"

        if extension == ".txt":
            return (
                path.read_text(
                    encoding="utf-8",
                    errors="ignore",
                ),
                "text/html",
            )

        if extension == ".docx":
            with open(path, "rb") as file:
                result = mammoth.convert_to_html(file)

            return result.value, "text/html"

        if extension == ".pptx":

            prs = Presentation(path)

            html = "<html><body>"

            for index, slide in enumerate(prs.slides):

                html += f"<h2>Slide {index + 1}</h2>"

                for shape in slide.shapes:

                    if hasattr(shape, "text"):

                        html += (
                            f"<p>{shape.text}</p>"
                        )

            html += "</body></html>"

            return html, "text/html"

        if extension == ".xlsx":

            wb = load_workbook(
                filename=path,
                data_only=True,
            )

            html = "<html><body>"

            for sheet in wb.worksheets:

                html += (
                    f"<h2>{sheet.title}</h2>"
                )

                html += "<table border='1' cellpadding='5'>"

                for row in sheet.iter_rows(
                    values_only=True,
                ):

                    html += "<tr>"

                    for cell in row:

                        html += (
                            f"<td>{cell if cell is not None else ''}</td>"
                        )

                    html += "</tr>"

                html += "</table><br/>"

            html += "</body></html>"

            return html, "text/html"

        return (
            "<h2>Preview not supported.</h2>",
            "text/html",
        )