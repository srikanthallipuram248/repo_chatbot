from __future__ import annotations

from typing import Any

from src.ai.prompts.system_prompt import SYSTEM_PROMPT
from src.core.config import settings


class PromptBuilder:
    """
    Build provider-independent prompts.

    Responsibilities:

        conversation history
                +
        retrieved evidence
                +
        current question
                +
        optional semantic context
                ↓
        provider-independent messages

    This class does not know which system produced the evidence.

    Evidence may originate from any currently supported or future
    capability. The builder treats all evidence uniformly.
    """

    MAX_HISTORY_MESSAGES = getattr(
        settings.ai,
        "MAX_HISTORY_MESSAGES",
        10,
    )

    MAX_CONTEXT_CHARACTERS = getattr(
        settings.ai,
        "MAX_CONTEXT_CHARACTERS",
        30_000,
    )

    _ALLOWED_ROLES = {
        "system",
        "user",
        "assistant",
    }

    _EVIDENCE_PROMPT = """
The application supplied the following evidence relevant to the
current request.

Use the evidence when it is relevant to answering the user's
question.

Evidence rules:

1. Prefer supplied evidence for claims that depend on the supplied
   information.

2. Combine relevant evidence when the answer requires information
   from multiple pieces of evidence.

3. Ignore evidence that is not relevant to the current question.

4. Do not invent facts, values, identifiers, names, dates, events,
   configurations, code, measurements, or other details that are
   not supported by the evidence or reliable general knowledge.

5. Distinguish between information directly supported by evidence
   and reasonable interpretation.

6. If the supplied evidence is insufficient to answer a question
   that depends on it, clearly state that the available information
   is insufficient.

7. General knowledge may be used when appropriate for explanation
   or when the question does not depend on private or supplied
   information.

8. Do not expose internal implementation details such as retrieval
   algorithms, vector representations, ranking scores, internal
   identifiers, or system-only metadata unless explicitly requested
   and appropriate.

9. Do not claim that information was found in a source unless the
   supplied evidence supports that claim.

10. When evidence from multiple sources differs, do not silently
    merge contradictory facts. Explain the relevant difference when
    it affects the answer.

The evidence is provided below.
""".strip()

    _NO_EVIDENCE_PROMPT = """
No external or application-provided evidence was supplied for this
request.

Answer using general knowledge when the question can reasonably be
answered without external or private information.

If the request clearly depends on information that is not present
in the supplied context, state that the required information is not
available rather than inventing an answer.
""".strip()

    # =========================================================
    # Public API
    # =========================================================

    def build(
        self,
        *,
        question: str,
        context: str = "",
        history: list[dict[str, Any]] | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Build provider-independent messages.
        """

        question = (
            question or ""
        ).strip()

        if not question:
            raise ValueError(
                "Question cannot be empty."
            )

        context = (
            context or ""
        ).strip()

        history = history or []
        metadata = metadata or {}

        context = self._limit_context(
            context
        )

        messages: list[dict[str, str]] = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT,
            }
        ]

        messages.extend(
            self._history_messages(
                history
            )
        )

        messages.append(
            {
                "role": "system",
                "content": (
                    self._EVIDENCE_PROMPT
                    if context
                    else self._NO_EVIDENCE_PROMPT
                ),
            }
        )

        if context:
            messages.append(
                {
                    "role": "system",
                    "content": (
                        "SUPPLIED EVIDENCE\n\n"
                        + context
                    ),
                }
            )

        messages.append(
            {
                "role": "user",
                "content": question,
            }
        )

        return {
            "messages": messages,
            "has_context": bool(context),
            "history_count": min(
                len(history),
                self.MAX_HISTORY_MESSAGES,
            ),
            "context_characters": len(
                context
            ),
            "metadata": metadata,
        }

    # =========================================================
    # History
    # =========================================================

    def _history_messages(
        self,
        history: list[dict[str, Any]],
    ) -> list[dict[str, str]]:
        """
        Convert conversation history into safe provider messages.
        """

        result: list[dict[str, str]] = []

        for message in history[
            -self.MAX_HISTORY_MESSAGES:
        ]:

            if not isinstance(
                message,
                dict,
            ):
                continue

            role = message.get(
                "role"
            )

            content = message.get(
                "content"
            )

            if role not in self._ALLOWED_ROLES:
                continue

            if content is None:
                continue

            content = str(
                content
            ).strip()

            if not content:
                continue

            result.append(
                {
                    "role": role,
                    "content": content,
                }
            )

        return result

    # =========================================================
    # Context
    # =========================================================

    def _limit_context(
        self,
        context: str,
    ) -> str:
        """
        Apply the final prompt-size safety boundary.

        Retrieval/context services should perform the primary
        evidence budgeting before reaching this layer.
        """

        if len(context) <= self.MAX_CONTEXT_CHARACTERS:
            return context

        import logging

        logger = logging.getLogger(
            __name__
        )

        logger.warning(
            "Evidence exceeded prompt limit: %d > %d",
            len(context),
            self.MAX_CONTEXT_CHARACTERS,
        )

        return context[
            : self.MAX_CONTEXT_CHARACTERS
        ]