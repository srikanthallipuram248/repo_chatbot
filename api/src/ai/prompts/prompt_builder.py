from __future__ import annotations

from typing import Any

from src.ai.prompts.system_prompt import SYSTEM_PROMPT
from src.core.config import settings


class PromptBuilder:
    """
    Build provider-independent prompts for the AI engine.

    Supports:

        conversation history
        +
        retrieved enterprise knowledge
        +
        current question

    The builder does not know where knowledge came from.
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

    _GROUNDING_PROMPT = """
Enterprise Knowledge

The following evidence was retrieved from the application's
connected knowledge sources.

Grounding rules:

1. Use the retrieved evidence as the primary source for
   enterprise-specific facts.
2. Answer the user's question using the relevant evidence.
3. Combine relevant information across multiple chunks when needed.
4. Ignore irrelevant or conflicting unrelated chunks.
5. Never invent document-specific facts, names, numbers, dates,
   policies, code, configuration, or other details.
6. If the retrieved evidence does not contain enough information,
   clearly say that the available knowledge is insufficient.
7. General knowledge may be used only to explain or clarify the
   retrieved evidence.
8. Never expose internal retrieval details such as chunk IDs,
   embedding values, vector scores, BM25 scores, or reranker scores.
9. Do not mention the retrieval process unless the user asks about it.

For images, screenshots, scanned documents, diagrams, charts,
and OCR content:

- Use available OCR and visual information.
- Distinguish clearly between what is visible and what is inferred.
- Explain errors, warnings, code, diagrams, tables, and charts when
  relevant to the question.
- Do not claim visual information that is not present in the evidence.

Retrieved evidence begins below.
""".strip()

    _NO_CONTEXT_PROMPT = """
No enterprise knowledge was retrieved.

Use general knowledge only when the question can be answered
without private or enterprise-specific information.

If the question depends on a document, repository, database,
connected application, or other unavailable enterprise source,
say that the required information was not found.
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
        Build the final provider-independent message list.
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

        history = (
            history or []
        )

        metadata = (
            metadata or {}
        )

        context = self._limit_context(
            context
        )

        messages = [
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
                    self._GROUNDING_PROMPT
                    if context
                    else self._NO_CONTEXT_PROMPT
                ),
            }
        )

        if context:
            messages.append(
                {
                    "role": "system",
                    "content": (
                        "RETRIEVED EVIDENCE\n\n"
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
            -self.MAX_HISTORY_MESSAGES :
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
        Prevent oversized prompts.

        ContextBuilder should normally perform the primary
        context budgeting; this is a final safety boundary.
        """

        if len(context) <= self.MAX_CONTEXT_CHARACTERS:
            return context

        logger = getattr(
            __import__(
                "logging"
            ),
            "getLogger",
        )(__name__)

        logger.warning(
            "Context exceeded prompt limit: %d > %d",
            len(context),
            self.MAX_CONTEXT_CHARACTERS,
        )

        return context[
            : self.MAX_CONTEXT_CHARACTERS
        ]