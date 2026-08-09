from __future__ import annotations

import json
import logging
from typing import Any

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq

from src.ai.prompts.intent_prompt import INTENT_SYSTEM_PROMPT
from src.core.config import settings

from src.modules.chat.constants.chat_intents import ChatIntent
from src.modules.chat.constants.chat_operations import ChatOperation
from src.modules.chat.constants.knowledge_sources import KnowledgeSource
from src.modules.chat.schemas.intent_result import IntentResult


logger = logging.getLogger(__name__)


class IntentDetector:
    """
    Enterprise LLM Intent Detector.

    Responsibilities
    ----------------
    - Understand the user's request.
    - Detect intent and operation.
    - Detect required knowledge sources.
    - Extract entities and filters.
    - Respect explicit document/repository scopes.
    - Support spelling-normalized questions.
    - Return a stable IntentResult.
    - Never crash the complete chat pipeline because of
      malformed LLM intent output.
    """

    def __init__(self) -> None:
        self.llm = ChatGroq(
            api_key=settings.ai.GROQ_API_KEY,
            model=settings.ai.GROQ_MODEL,
            temperature=0.0,
        )

        self.chain = ChatPromptTemplate.from_messages(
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
        ) | self.llm | StrOutputParser()

    # ==========================================================
    # Public API
    # ==========================================================

    def detect(
        self,
        question: str,
        *,
        context: str | None = None,
        document_ids: list[int] | None = None,
        image_ids: list[int] | None = None,
        repository_id: str | None = None,
    ) -> IntentResult:
        """
        Detect the user's intent and required knowledge sources.

        Explicit application scopes are enforced after LLM
        classification.

        Example:

            "what is session managment?"

        should be classified independently from the spelling
        mistake. Query normalization/rewrite should ideally happen
        before this method is called.
        """

        question = (question or "").strip()

        if not question:
            logger.warning(
                "Intent detection skipped: empty question."
            )
            return self._unknown(
                "Empty question."
            )

        logger.info(
            "Intent detection started | question=%s",
            question,
        )

        capabilities = self._capabilities()

        prompt = self._build_prompt(
            question=question,
            context=context,
            document_ids=document_ids,
            image_ids=image_ids,
            repository_id=repository_id,
        )

        try:
            logger.debug(
                "Intent detector capabilities | intents=%s | "
                "operations=%s | sources=%s",
                capabilities["intents"],
                capabilities["operations"],
                capabilities["sources"],
            )

            response = self.chain.invoke(
                {
                    "question": prompt,
                    "intents": capabilities["intents"],
                    "operations": capabilities["operations"],
                    "sources": capabilities["sources"],
                }
            )

            logger.debug(
                "Intent detector raw response: %s",
                response,
            )

            result = self._parse_response(
                response
            )

            result = self._apply_scope(
                result=result,
                document_ids=document_ids,
                image_ids=image_ids,
                repository_id=repository_id,
            )

            logger.info(
                (
                    "Intent detection completed | "
                    "intent=%s | operation=%s | "
                    "sources=%s | confidence=%.3f"
                ),
                result.intent,
                result.operation,
                result.sources,
                result.confidence,
            )

            return result

        except Exception as exc:
            logger.exception(
                "Intent detection failed."
            )

            fallback = self._fallback_for_question(
                question=question,
                reason=(
                    "Intent detection failed: "
                    f"{exc}"
                ),
            )

            return self._apply_scope(
                result=fallback,
                document_ids=document_ids,
                image_ids=image_ids,
                repository_id=repository_id,
            )

    # ==========================================================
    # Capabilities
    # ==========================================================

    def _capabilities(
        self,
    ) -> dict[str, str]:
        """
        Expose application capabilities to the LLM.

        The values come directly from the application enums,
        so adding a new enum automatically exposes it here.
        """

        return {
            "intents": self._enum_values(
                ChatIntent
            ),
            "operations": self._enum_values(
                ChatOperation
            ),
            "sources": self._source_capabilities(),
        }

    @staticmethod
    def _enum_values(
        enum_type: Any,
    ) -> str:
        return ", ".join(
            str(member.value)
            for member in enum_type
            if getattr(
                member,
                "value",
                None,
            )
            is not None
        )

    @staticmethod
    def _source_capabilities() -> str:
        return """
file:
User-provided files and uploaded enterprise documents.

media:
Images, screenshots and other visual content.

archive:
Archived application resources.

repository:
Source-code repositories and repository content.

database:
Structured business or application data.

storage:
External or connected storage systems.

application:
Connected enterprise applications.

api:
External API-provided information.

web:
Current external web information.

local:
Local resources outside managed application content.

memory:
Conversation history and previously available context.

unknown:
No suitable knowledge source.
""".strip()

    # ==========================================================
    # Prompt
    # ==========================================================

    @staticmethod
    def _build_prompt(
        *,
        question: str,
        context: str | None,
        document_ids: list[int] | None,
        image_ids: list[int] | None,
        repository_id: str | None,
    ) -> str:
        sections: list[str] = []

        if context:
            sections.append(
                "Conversation context:\n"
                + context.strip()
            )

        if document_ids:
            sections.append(
                "Explicit document scope:\n"
                + str(document_ids)
            )
        
        if image_ids:
            sections.append(
                "Explicit image scope:\n"
                + str(image_ids)
            )

        if repository_id:
            sections.append(
                "Explicit repository scope:\n"
                + str(repository_id)
            )

        sections.append(
            "Current request:\n"
            + question
        )

        return "\n\n".join(
            sections
        )

    # ==========================================================
    # Scope Enforcement
    # ==========================================================

    def _apply_scope(
        *,
        result: IntentResult,
        document_ids: list[int] | None,
        image_ids: list[int] | None,
        repository_id: str | None,
    ) -> IntentResult:
        """
        Apply application-controlled knowledge scopes.

        The LLM cannot remove an explicitly selected document
        or repository scope.
        """
        
        # --------------------------------------------------
        # Explicit image selection
        # --------------------------------------------------

        if (
            image_ids
            and KnowledgeSource.MEDIA not in sources
        ):
            sources.append(
                KnowledgeSource.MEDIA
            )
            

        sources = list(
            result.sources or []
        )

        # --------------------------------------------------
        # Explicit document selection
        # --------------------------------------------------

        if (
            document_ids
            and KnowledgeSource.FILE not in sources
        ):
            sources.append(
                KnowledgeSource.FILE
            )

        # --------------------------------------------------
        # Explicit repository selection
        # --------------------------------------------------

        if (
            repository_id
            and KnowledgeSource.REPOSITORY not in sources
        ):
            sources.append(
                KnowledgeSource.REPOSITORY
            )

        return IntentResult(
            intent=result.intent,
            operation=result.operation,
            sources=sources,
            entities=list(
                result.entities or []
            ),
            filters=dict(
                result.filters or {}
            ),
            metadata=dict(
                result.metadata or {}
            ),
            confidence=result.confidence,
            reason=result.reason,
        )

    # ==========================================================
    # Response Parsing
    # ==========================================================

    def _parse_response(
        self,
        response: str | None,
    ) -> IntentResult:
        data = self._parse_json(
            response
        )

        if not data:
            logger.warning(
                "Intent detector returned invalid JSON."
            )

            return self._unknown(
                "Invalid intent detector response."
            )

        return IntentResult(
            intent=self._enum(
                ChatIntent,
                data.get("intent"),
                ChatIntent.UNKNOWN,
            ),
            operation=self._enum(
                ChatOperation,
                data.get("operation"),
                ChatOperation.UNKNOWN,
            ),
            sources=self._sources(
                data.get("sources")
            ),
            entities=self._strings(
                data.get("entities")
            ),
            filters=self._dict(
                data.get("filters")
            ),
            metadata=self._dict(
                data.get("metadata")
            ),
            confidence=self._confidence(
                data.get("confidence")
            ),
            reason=str(
                data.get(
                    "reason",
                    "",
                )
            ),
        )

    # ==========================================================
    # JSON Parsing
    # ==========================================================

    @staticmethod
    def _parse_json(
        response: str | None,
    ) -> dict[str, Any] | None:

        if not response:
            return None

        text = response.strip()

        # --------------------------------------------------
        # Normal JSON
        # --------------------------------------------------

        try:
            value = json.loads(
                text
            )

            if isinstance(
                value,
                dict,
            ):
                return value

        except json.JSONDecodeError:
            pass

        # --------------------------------------------------
        # Markdown JSON
        # --------------------------------------------------

        if "```" in text:

            cleaned = (
                text
                .replace(
                    "```json",
                    "",
                )
                .replace(
                    "```JSON",
                    "",
                )
                .replace(
                    "```",
                    "",
                )
                .strip()
            )

            try:
                value = json.loads(
                    cleaned
                )

                if isinstance(
                    value,
                    dict,
                ):
                    return value

            except json.JSONDecodeError:
                pass

        # --------------------------------------------------
        # Try extracting JSON object from surrounding text
        # --------------------------------------------------

        start = text.find("{")
        end = text.rfind("}")

        if (
            start >= 0
            and end > start
        ):
            candidate = text[
                start : end + 1
            ]

            try:
                value = json.loads(
                    candidate
                )

                if isinstance(
                    value,
                    dict,
                ):
                    return value

            except json.JSONDecodeError:
                pass

        return None

    # ==========================================================
    # Enum
    # ==========================================================

    @staticmethod
    def _enum(
        enum_type: Any,
        value: Any,
        default: Any,
    ) -> Any:

        if value is None:
            return default

        try:
            return enum_type(
                str(value)
                .strip()
                .lower()
            )

        except (
            ValueError,
            TypeError,
        ):
            return default

    # ==========================================================
    # Sources
    # ==========================================================

    @staticmethod
    def _sources(
        value: Any,
    ) -> list[KnowledgeSource]:

        if not isinstance(
            value,
            list,
        ):
            return []

        result: list[
            KnowledgeSource
        ] = []

        for item in value:

            source = IntentDetector._enum(
                KnowledgeSource,
                item,
                KnowledgeSource.UNKNOWN,
            )

            if (
                source
                != KnowledgeSource.UNKNOWN
                and source not in result
            ):
                result.append(
                    source
                )

        return result

    # ==========================================================
    # Generic Values
    # ==========================================================

    @staticmethod
    def _strings(
        value: Any,
    ) -> list[str]:

        if not isinstance(
            value,
            list,
        ):
            return []

        result: list[str] = []

        for item in value:

            if item is None:
                continue

            text = str(
                item
            ).strip()

            if text:
                result.append(
                    text
                )

        return result

    @staticmethod
    def _dict(
        value: Any,
    ) -> dict[str, Any]:

        if isinstance(
            value,
            dict,
        ):
            return dict(value)

        return {}

    @staticmethod
    def _confidence(
        value: Any,
    ) -> float:

        try:
            confidence = float(
                value
            )

        except (
            TypeError,
            ValueError,
        ):
            return 0.0

        return max(
            0.0,
            min(
                1.0,
                confidence,
            ),
        )

    # ==========================================================
    # Fallback
    # ==========================================================

    @staticmethod
    def _fallback_for_question(
        *,
        question: str,
        reason: str,
    ) -> IntentResult:
        """
        Safe fallback when the LLM intent detector fails.

        Do not automatically select document retrieval.
        Explicit document/repository scopes are applied later
        by _apply_scope().
        """

        return IntentResult(
            intent=ChatIntent.UNKNOWN,
            operation=ChatOperation.UNKNOWN,
            sources=[],
            entities=[],
            filters={},
            metadata={
                "fallback": True,
                "fallback_question": question,
            },
            confidence=0.0,
            reason=reason,
        )

    @staticmethod
    def _unknown(
        reason: str,
    ) -> IntentResult:

        return IntentResult(
            intent=ChatIntent.UNKNOWN,
            operation=ChatOperation.UNKNOWN,
            sources=[],
            entities=[],
            filters={},
            metadata={},
            confidence=0.0,
            reason=reason,
        )


intent_detector = IntentDetector()