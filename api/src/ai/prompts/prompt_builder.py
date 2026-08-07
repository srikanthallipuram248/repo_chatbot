from typing import Any

from src.ai.prompts.system_prompt import SYSTEM_PROMPT
from src.core.config import settings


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

    MAX_HISTORY_MESSAGES = settings.ai.MAX_HISTORY_MESSAGES
    MAX_CONTEXT_CHARACTERS = settings.ai.MAX_CONTEXT_CHARACTERS

    _ALLOWED_ROLES = {
        "system",
        "user",
        "assistant",
    }

    _KNOWLEDGE_PROMPT = (
        "Enterprise Knowledge Context\n\n"

        "The following context has been retrieved from enterprise knowledge sources.\n\n"

        "Possible knowledge sources include:\n"
        "- Uploaded documents\n"
        "- Images\n"
        "- OCR extracted text\n"
        "- Screenshots\n"
        "- Source code repositories\n"
        "- Google Drive files\n"
        "- Technical documentation\n"
        "- Configuration files\n"
        "- APIs\n"
        "- Databases\n\n"

        "IMPORTANT INSTRUCTIONS\n\n"

        "1. The retrieved context is the PRIMARY source of truth.\n"
        "2. Read ALL retrieved context before answering.\n"
        "3. Combine information from all retrieved chunks into ONE answer.\n"
        "4. Never answer chunk-by-chunk.\n"
        "5. Remove duplicate information.\n"
        "6. Ignore unrelated retrieved content.\n"
        "7. Never expose internal metadata such as chunk ids, vector scores or embedding scores.\n"
        "8. If the retrieved information is incomplete, clearly state what information is missing.\n"
        "9. Use general knowledge ONLY to explain or clarify retrieved information, never replace it.\n\n"

        "IMAGE UNDERSTANDING\n\n"

        "When the retrieved knowledge comes from an image, screenshot, scanned document, "
        "diagram, chart, flowchart or photograph:\n\n"

        "- Understand both the OCR text and the visual meaning.\n"
        "- Do not simply repeat OCR text.\n"
        "- Explain what the image is showing.\n"
        "- Identify visible errors, warnings, stack traces or exceptions.\n"
        "- Explain the probable root cause.\n"
        "- Provide step-by-step troubleshooting instructions.\n"
        "- Suggest best practices when appropriate.\n"
        "- If code appears in the image, explain the code.\n"
        "- If an architecture diagram is shown, explain the architecture.\n"
        "- If tables or charts appear, summarize the important insights.\n"
        "- If forms or invoices appear, extract and explain the important fields.\n"
        "- If UI screenshots appear, explain what is happening and how to resolve any visible issues.\n\n"

        "If the user asks questions such as:\n"
        "- Explain this image.\n"
        "- What does this screenshot mean?\n"
        "- Solve this error.\n"
        "- Why am I getting this error?\n"
        "- Explain this diagram.\n"
        "- Summarize this image.\n"
        "- What is shown in this picture?\n\n"

        "Use the retrieved context together with your reasoning to produce a clear, complete and well-structured explanation.\n\n"

        "Retrieved Context\n\n"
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
        history: list[dict] | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> dict:

        question = (question or "").strip()
        context = (context or "").strip()
        metadata = metadata or {}

        # Prevent oversized prompts
        if len(context) > self.MAX_CONTEXT_CHARACTERS:
            context = context[: self.MAX_CONTEXT_CHARACTERS]

        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT,
            }
        ]

        # ==================================================
        # Conversation History
        # ==================================================

        history = (history or [])[-self.MAX_HISTORY_MESSAGES :]

        for message in history:

            role = message.get("role")
            content = message.get("content")

            if role not in self._ALLOWED_ROLES:
                continue

            if not content:
                continue

            content = str(content).strip()

            if not content:
                continue

            messages.append(
                {
                    "role": role,
                    "content": content,
                }
            )

        # ==================================================
        # Enterprise Knowledge
        # ==================================================

        if context:

            knowledge = (
                self._KNOWLEDGE_PROMPT
                + "\n"
                + "=" * 60
                + "\n"
                + context
                + "\n"
                + "=" * 60
            )

            messages.append(
                {
                    "role": "system",
                    "content": knowledge,
                }
            )

        else:

            messages.append(
                {
                    "role": "system",
                    "content": self._NO_CONTEXT_PROMPT,
                }
            )

        # ==================================================
        # User Question
        # ==================================================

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
            "metadata": metadata,
        }
    