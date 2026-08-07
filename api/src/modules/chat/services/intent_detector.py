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

from src.modules.chat.constants.chat_operations import (
    ChatOperation,
)

from src.modules.chat.constants.knowledge_sources import (
    KnowledgeSource,
)

from src.modules.chat.schemas.intent_result import (
    IntentResult,
)

class IntentDetector:
    """
    Enterprise Intent Detector.

    Responsibilities
    ----------------

    • Detect user intent

    • Detect requested operation

    • Detect required knowledge sources

    • Extract entities

    • Extract filters

    • Fall back to the LLM when rule-based detection
      cannot confidently classify the request.

    This detector is intentionally independent of
    repositories, databases, cloud providers,
    document formats, or enterprise products.
    """

    INTENT_RULES = {
        ChatIntent.KNOWLEDGE: (),
        ChatIntent.ANALYZE: (),
        ChatIntent.GENERATE: (),
        ChatIntent.AUTOMATION: (),
        ChatIntent.CONVERSATION: (),
    }

    OPERATION_RULES: dict[ChatOperation, tuple[str, ...]] = {
        ChatOperation.SEARCH: (),
        ChatOperation.READ: (),
        ChatOperation.LIST: (),
        ChatOperation.GET: (),
        ChatOperation.COUNT: (),
        ChatOperation.SUMMARIZE: (),
        ChatOperation.ANALYZE: (),
        ChatOperation.COMPARE: (),
        ChatOperation.GENERATE: (),
        ChatOperation.CREATE: (),
        ChatOperation.UPDATE: (),
        ChatOperation.DELETE: (),
        ChatOperation.EXECUTE: (),
    }

    SOURCE_RULES: dict[KnowledgeSource, tuple[str, ...]] = {
        KnowledgeSource.FILE: (),
        KnowledgeSource.MEDIA: (),
        KnowledgeSource.ARCHIVE: (),
        KnowledgeSource.REPOSITORY: (),
        KnowledgeSource.DATABASE: (),
        KnowledgeSource.STORAGE: (),
        KnowledgeSource.APPLICATION: (),
        KnowledgeSource.API: (),
        KnowledgeSource.WEB: (),
        KnowledgeSource.LOCAL: (),
        KnowledgeSource.MEMORY: (),
    }

    ENTITY_PATTERNS = (
        r'"([^"]+)"',
        r"'([^']+)'",
        r"`([^`]+)`",
        r"\b[\w\-]+\.[A-Za-z0-9]+\b",
        r"https?://[^\s]+",
    )

    FILTER_KEYWORDS = (
        "today",
        "yesterday",
        "latest",
        "recent",
        "first",
        "last",
        "top",
        "bottom",
    )

    def __init__(self) -> None:

        self.llm = ChatGroq(
            api_key=settings.ai.GROQ_API_KEY,
            model=settings.ai.GROQ_MODEL,
            temperature=settings.ai.TEMPERATURE,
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


    def detect(
        self,
        question: str,
    ) -> IntentResult:

        question = question.strip()

        if not question:

            return IntentResult(
                intent=ChatIntent.UNKNOWN,
                operation=ChatOperation.UNKNOWN,
                reason="Empty question.",
            )

        rule_result = self._rule_based_detection(
            question,
        )

        if (
            rule_result.intent != ChatIntent.UNKNOWN
            and rule_result.operation != ChatOperation.UNKNOWN
        ):
            return rule_result

        return self._llm_detection(
            question,
            rule_result,
        )


    def _rule_based_detection(
        self,
        question: str,
    ) -> IntentResult:

        question_lower = question.lower()

        intent = self._detect_intent(
            question_lower,
        )

        operation = self._detect_operation(
            question_lower,
        )

        sources = self._detect_sources(
            question_lower,
        )

        entities = self._extract_entities(
            question,
        )

        filters = self._extract_filters(
            question_lower,
        )

        score = 0

        if intent != ChatIntent.UNKNOWN:
            score += 1

        if operation != ChatOperation.UNKNOWN:
            score += 1

        if sources:
            score += 1

        if entities:
            score += 1

        confidence = score / 4

        return IntentResult(
            intent=intent,
            operation=operation,
            sources=sources,
            entities=entities,
            filters=filters,
            confidence=confidence,
            reason="Rule based detection.",
        )


    def _detect_intent(
        self,
        question: str,
    ) -> ChatIntent:

        for intent, keywords in self.INTENT_RULES.items():

            for keyword in keywords:

                if re.search(
                    rf"\b{re.escape(keyword)}\b",
                    question,
                ):
                    return intent

        return ChatIntent.UNKNOWN


    def _detect_operation(
        self,
        question: str,
    ) -> ChatOperation:

        for operation, keywords in self.OPERATION_RULES.items():

            for keyword in keywords:

                if re.search(
                    rf"\b{re.escape(keyword)}\b",
                    question,
                ):
                    return operation

        return ChatOperation.UNKNOWN



    def _detect_sources(
        self,
        question: str,
    ) -> list[KnowledgeSource]:

        sources = []

        for source, keywords in self.SOURCE_RULES.items():

            for keyword in keywords:

                if re.search(
                    rf"\b{re.escape(keyword)}\b",
                    question,
                ):

                    sources.append(
                        source,
                    )

                    break

        return sources

    def _extract_entities(
        self,
        question: str,
    ) -> list[str]:

        entities = []

        for pattern in self.ENTITY_PATTERNS:

            entities.extend(
                re.findall(
                    pattern,
                    question,
                )
            )

        return sorted(
            set(entities),
        )

    def _extract_filters(
        self,
        question: str,
    ) -> dict:

        filters = {}

        for keyword in self.FILTER_KEYWORDS:

            if keyword in question:
                filters.setdefault(
                    "keywords",
                    [],
                ).append(keyword)

        return filters


    def _llm_detection(
        self,
        question: str,
        partial_result: IntentResult,
    ) -> IntentResult:

        response = self.chain.invoke(
            {
                "question": question,
            }
        )

        try:

            result = json.loads(response)

            return IntentResult(
                intent=self._safe_enum(
                    ChatIntent,
                    result.get("intent"),
                    partial_result.intent,
                ),
                operation=self._safe_enum(
                    ChatOperation,
                    result.get("operation"),
                    partial_result.operation,
                ),
                sources=[
                    self._safe_enum(
                        KnowledgeSource,
                        source,
                        KnowledgeSource.UNKNOWN,
                    )
                    for source in result.get(
                        "sources",
                        [],
                    )
                ],
                entities=result.get(
                    "entities",
                    [],
                ),
                filters=result.get(
                    "filters",
                    {},
                ),
                metadata=result.get(
                    "metadata",
                    {},
                ),
                confidence=float(
                    result.get(
                        "confidence",
                        partial_result.confidence,
                    )
                ),
                reason=result.get(
                    "reason",
                    "LLM classification.",
                ),
            )

        except Exception:

            return partial_result



    @staticmethod
    def _safe_enum(
        enum_type,
        value,
        default,
    ):

        if value is None:
            return default

        try:

            return enum_type(
                str(value).lower(),
            )

        except Exception:

            return default

intent_detector = IntentDetector()