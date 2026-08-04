from __future__ import annotations

import json
import re

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq

from src.ai.prompts.intent_prompt import (
    INTENT_SYSTEM_PROMPT,
)
from src.core.config import settings
from src.modules.chat.constants.chat_intents import (
    ChatIntent,
)
from src.modules.chat.schemas.intent_result import (
    IntentResult,
)


class IntentDetector:
    """
    Hybrid Intent Detector.

    Flow

    Question
        │
        ├── Rule Based
        │       │
        │       ├── Match → Return
        │       │
        │       ▼
        └── LLM
    """

    RULES: dict[ChatIntent, list[str]] = {
        ChatIntent.DATABASE: [
            "database",
            "table",
            "tables",
            "schema",
            "column",
            "columns",
            "row",
            "rows",
            "record",
            "records",
            "sql",
            "postgres",
            "postgresql",
            "mysql",
            "oracle",
            "sqlite",
            "mongodb",
            "select",
            "insert",
            "update",
            "delete",
            "count",
            "sum",
            "avg",
            "group by",
            "sales_data",
        ],
        ChatIntent.REPOSITORY: [
            "repository",
            "repo",
            "github",
            "gitlab",
            "bitbucket",
            "branch",
            "commit",
            "architecture",
            "source code",
            "codebase",
            "project",
            "module",
            "class",
            "function",
            "api",
        ],
        ChatIntent.DOCUMENT: [
            "document",
            "pdf",
            "doc",
            "docx",
            "ppt",
            "pptx",
            "excel",
            "xlsx",
            "csv",
            "file",
            "summarize",
            "extract",
            "uploaded file",
        ],
        ChatIntent.GOOGLE_DRIVE: [
            "google drive",
            "drive",
            "shared drive",
        ],
        ChatIntent.WEB: [
            "search web",
            "internet",
            "google",
            "latest",
            "news",
            "today",
        ],
        ChatIntent.IMAGE: [
            "image",
            "photo",
            "picture",
            "draw",
            "generate image",
            "design",
        ],
        ChatIntent.DASHBOARD: [
            "dashboard",
            "analytics",
            "report",
            "graph",
            "chart",
            "visualization",
        ],
    }

    def __init__(self) -> None:

        self.llm = ChatGroq(
            api_key=settings.ai.GROQ_API_KEY,
            model=settings.ai.GROQ_MODEL,
            temperature=0,
        )

        self.chain = (
            ChatPromptTemplate.from_messages(
                [
                    (
                        "system",
                        INTENT_SYSTEM_PROMPT,
                    ),
                    (
                        "human",
                        "{question}",
                    ),
                ]
            )
            | self.llm
            | StrOutputParser()
        )

    # =====================================================
    # Public
    # =====================================================

    def detect(
        self,
        question: str,
    ) -> IntentResult:

        question_lower = question.lower()

        rule_result = self._rule_based_detection(
            question_lower,
        )

        if rule_result:
            return rule_result

        return self._llm_detection(
            question,
        )

    # =====================================================
    # Rule Based
    # =====================================================

    def _rule_based_detection(
        self,
        question: str,
    ) -> IntentResult | None:

        for intent, keywords in self.RULES.items():

            for keyword in keywords:

                if re.search(
                    rf"\b{re.escape(keyword)}\b",
                    question,
                ):
                    return IntentResult(
                        intent=intent,
                        confidence=0.99,
                        reason=f"Matched keyword '{keyword}'",
                    )

        return None

    # =====================================================
    # LLM
    # =====================================================

    def _llm_detection(
        self,
        question: str,
    ) -> IntentResult:

        response = self.chain.invoke(
            {
                "question": question,
            }
        )

        try:

            result = json.loads(response)

            return IntentResult(
                intent=ChatIntent(
                    result["intent"].lower(),
                ),
                confidence=float(
                    result["confidence"],
                ),
                reason=result.get(
                    "reason",
                    "",
                ),
            )

        except Exception:

            return IntentResult(
                intent=ChatIntent.GENERAL,
                confidence=0.50,
                reason="Unable to classify intent.",
            )


intent_detector = IntentDetector()