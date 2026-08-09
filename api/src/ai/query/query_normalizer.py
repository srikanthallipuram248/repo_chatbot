"""
Generic query normalization.

Keeps query processing fast and local.
No LLM call is made here.
"""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(slots=True)
class NormalizedQuery:
    original: str
    normalized: str
    changed: bool


class QueryNormalizer:
    """
    Lightweight preprocessing for user queries.

    Responsibilities:
    - Normalize whitespace
    - Normalize newlines
    - Remove accidental control characters
    - Preserve technical terms
    - Avoid aggressive rewriting
    """

    _SPACE = re.compile(r"[ \t]+")
    _NEWLINES = re.compile(r"\s*\n\s*")
    _CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")

    def normalize(self, query: str) -> NormalizedQuery:
        original = (query or "").strip()

        if not original:
            return NormalizedQuery(
                original="",
                normalized="",
                changed=False,
            )

        value = self._CONTROL.sub(" ", original)
        value = self._NEWLINES.sub(" ", value)
        value = self._SPACE.sub(" ", value)
        value = value.strip()

        return NormalizedQuery(
            original=original,
            normalized=value,
            changed=value != original,
        )


query_normalizer = QueryNormalizer()