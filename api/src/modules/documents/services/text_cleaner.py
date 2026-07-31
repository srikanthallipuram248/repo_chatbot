"""
Enterprise Text Cleaning Service

Responsibilities
----------------
- Normalize whitespace
- Normalize newlines
- Remove control characters
- Preserve paragraph boundaries
"""

from __future__ import annotations

import re


class TextCleaner:
    """
    Cleans extracted document text before chunking.
    """

    _MULTI_SPACE_PATTERN = re.compile(r"\s+")
    _MULTI_NEWLINE_PATTERN = re.compile(r"\n{3,}")

    def clean(
        self,
        text: str,
    ) -> str:
        """
        Clean extracted document text.
        """

        if not isinstance(text, str):
            raise TypeError(
                "Text must be a string."
            )

        if not text.strip():
            return ""

        text = self._normalize_newlines(text)
        text = self._remove_control_characters(text)
        text = self._normalize_whitespace(text)
        text = self._remove_extra_blank_lines(text)

        return text.strip()

    # ======================================================
    # Normalize Newlines
    # ======================================================

    @staticmethod
    def _normalize_newlines(
        text: str,
    ) -> str:
        """
        Normalize all newline characters to '\n'.
        """

        return (
            text.replace("\r\n", "\n")
            .replace("\r", "\n")
        )

    # ======================================================
    # Remove Control Characters
    # ======================================================

    @staticmethod
    def _remove_control_characters(
        text: str,
    ) -> str:
        """
        Remove non-printable control characters.

        Keeps:
        - newline
        - printable characters

        Converts:
        - tab -> space
        """

        cleaned: list[str] = []

        for char in text:

            if char == "\n":
                cleaned.append(char)

            elif char == "\t":
                cleaned.append(" ")

            elif char.isprintable():
                cleaned.append(char)

        return "".join(cleaned)

    # ======================================================
    # Normalize Whitespace
    # ======================================================

    def _normalize_whitespace(
        self,
        text: str,
    ) -> str:
        """
        Collapse multiple spaces within each line.
        """

        cleaned_lines = []

        for line in text.split("\n"):

            line = self._MULTI_SPACE_PATTERN.sub(
                " ",
                line,
            )

            cleaned_lines.append(
                line.strip()
            )

        return "\n".join(cleaned_lines)

    # ======================================================
    # Remove Extra Blank Lines
    # ======================================================

    def _remove_extra_blank_lines(
        self,
        text: str,
    ) -> str:
        """
        Limit consecutive blank lines to two.
        """

        return self._MULTI_NEWLINE_PATTERN.sub(
            "\n\n",
            text,
        )