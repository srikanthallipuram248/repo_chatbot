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

        "The following information has been retrieved from one or more enterprise "
        "knowledge sources such as documents, source code repositories, APIs, "
        "configuration files, technical documentation, spreadsheets, or web content.\n\n"

        "Treat this retrieved information as the PRIMARY source of truth.\n\n"

        "Instructions:\n"
        "1. Read all retrieved information before answering.\n"
        "2. Use only information that is relevant to the user's question.\n"
        "3. Combine information from multiple sources when appropriate.\n"
        "4. Produce one coherent answer instead of answering source-by-source.\n"
        "5. Summarize naturally instead of copying large blocks of text.\n"
        "6. Never invent information that is not supported by the retrieved context.\n"
        "7. If the retrieved context is insufficient, clearly state that instead of guessing.\n"
        "8. Preserve exact code, API names, class names, method names, commands, "
        "configuration keys, SQL, JSON, YAML, XML, environment variables, version "
        "numbers, and technical identifiers whenever they are relevant.\n"
        "9. Do not expose internal retrieval metadata such as chunk IDs, repository IDs, "
        "vector scores, embedding scores, or document IDs.\n\n"

        "Repository-specific guidance:\n"
        "- Filenames, folders, modules, packages, services, routers, controllers, "
        "models, database files, configuration files, and entry points are important "
        "repository information.\n"
        "- If the user asks where something is implemented, identify the relevant "
        "filename(s) first and then explain their purpose.\n"
        "- If multiple files are relevant, list the most relevant ones first.\n"
        "- If the user asks to show a file, identify the matching filename(s) before "
        "summarizing the implementation.\n\n"

        "Document-specific guidance:\n"
        "- When answering questions from documents, summarize the important content.\n"
        "- Mention document titles or filenames only when they help answer the question "
        "or when the user explicitly asks for them.\n\n"

        "Retrieved Knowledge:\n\n"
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

    