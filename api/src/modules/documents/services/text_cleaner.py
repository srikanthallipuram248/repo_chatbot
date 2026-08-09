"""
Generic text cleaning service.

Keeps document structure while normalizing extracted text.
"""

from __future__ import annotations

import re


class TextCleaner:
    """Normalize extracted text without destroying source structure."""

    _WHITESPACE = re.compile(r"[ \t]+")
    _BLANK_LINES = re.compile(r"\n{3,}")
    _CONTROL_CHARS = re.compile(
        r"[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]"
    )

    def clean(self, text: str) -> str:
        if not isinstance(text, str):
            raise TypeError("Text must be a string.")

        if not text.strip():
            return ""

        text = text.replace("\r\n", "\n").replace("\r", "\n")
        text = self._CONTROL_CHARS.sub("", text)

        lines = [
            self._WHITESPACE.sub(" ", line).strip()
            for line in text.split("\n")
        ]

        return self._BLANK_LINES.sub(
            "\n\n",
            "\n".join(lines),
        ).strip()