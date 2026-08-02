from typing import List

from src.ai.prompts.system_prompt import SYSTEM_PROMPT


class PromptBuilder:
    """
    Enterprise Prompt Builder

    Responsibilities
    ----------------
    - Add global system prompt
    - Preserve conversation history
    - Inject retrieved enterprise knowledge
    - Build provider-independent prompt
    """

    MAX_HISTORY_MESSAGES = 20

    _ALLOWED_ROLES = {
        "system",
        "user",
        "assistant",
    }

    _KNOWLEDGE_PROMPT = (
        "Enterprise Knowledge Context\n\n"

        "The following context has been retrieved from one or more enterprise knowledge sources.\n\n"

        "Possible knowledge sources include:\n"
        "- Uploaded documents\n"
        "- Images (OCR and image understanding)\n"
        "- Source code repositories\n"
        "- Google Drive files\n"
        "- Technical documentation\n"
        "- Configuration files\n"
        "- APIs\n"
        "- Databases\n\n"

        "IMPORTANT RULES\n"

        "1. Treat the retrieved knowledge as the PRIMARY source.\n"
        "2. Read ALL retrieved information before answering.\n"
        "3. Combine information from multiple retrieved chunks.\n"
        "4. Produce ONE final answer.\n"
        "5. Never answer chunk-by-chunk.\n"
        "6. Never repeat the same information.\n"
        "7. Remove duplicate information.\n"
        "8. Summarize naturally instead of copying.\n"
        "9. Ignore unrelated retrieved content.\n"
        "10. Never expose chunk ids, vector scores, embedding scores or internal metadata.\n"
        "11. If retrieved knowledge is insufficient, explicitly say what is missing.\n"
        "12. Use general knowledge ONLY to explain retrieved knowledge, never to replace it.\n"

        "\nRetrieved Context\n\n"
    )

    _NO_CONTEXT_PROMPT = (
        "No enterprise knowledge was retrieved.\n\n"
        "Answer using general knowledge only if the answer does not require "
        "repository-specific or document-specific information.\n"
        "If the question depends on unavailable enterprise knowledge, "
        "state that the information could not be found."
    )

    def build(
        self,
        *,
        question: str,
        context: str,
        history: List[dict] | None = None,
    ) -> dict:

        question = (question or "").strip()
        context = (context or "").strip()

        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT,
            }
        ]

        # ==========================================
        # Conversation History
        # ==========================================

        history = (history or [])[-self.MAX_HISTORY_MESSAGES:]

        for message in history:

            role = message.get("role")
            content = message.get("content")

            if (
                role in self._ALLOWED_ROLES
                and content
            ):
                messages.append(
                    {
                        "role": role,
                        "content": content.strip(),
                    }
                )

        # ==========================================
        # Enterprise Knowledge
        # ==========================================

        if context:

            messages.append(
                {
                    "role": "system",
                    "content": (
                        self._KNOWLEDGE_PROMPT
                        + context
                    ),
                }
            )

        else:

            messages.append(
                {
                    "role": "system",
                    "content": self._NO_CONTEXT_PROMPT,
                }
            )

        # ==========================================
        # User Question
        # ==========================================

        messages.append(
            {
                "role": "user",
                "content": question,
            }
        )

        return {
            "messages": messages,
            "has_context": bool(context),
            "history_count": len(history),
        }

    