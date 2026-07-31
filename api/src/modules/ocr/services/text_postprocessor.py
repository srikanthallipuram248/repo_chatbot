from __future__ import annotations

import re


class TextPostprocessor:
    """
    Cleans OCR extracted text before indexing or sending to the LLM.
    """

    def clean(
        self,
        text: str,
    ) -> str:
        """
        Execute the complete text cleaning pipeline.
        """

        if not text:
            return ""

        text = self._normalize_newlines(text)

        text = self._remove_extra_spaces(text)

        text = self._remove_duplicate_blank_lines(text)

        text = self._remove_non_printable(text)

        return text.strip()

    def _normalize_newlines(
        self,
        text: str,
    ) -> str:

        return text.replace("\r\n", "\n").replace("\r", "\n")

    def _remove_extra_spaces(
        self,
        text: str,
    ) -> str:

        return re.sub(r"[ \t]+", " ", text)

    def _remove_duplicate_blank_lines(
        self,
        text: str,
    ) -> str:

        return re.sub(r"\n{3,}", "\n\n", text)

    def _remove_non_printable(
        self,
        text: str,
    ) -> str:

        return "".join(
            character
            for character in text
            if character.isprintable() or character == "\n"
        )