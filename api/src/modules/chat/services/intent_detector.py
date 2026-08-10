from __future__ import annotations

import json
import logging
from typing import Any

from src.ai.prompts.intent_prompt import INTENT_SYSTEM_PROMPT
from src.core.config import settings
from src.ai.providers.provider_factory import ProviderFactory

from src.modules.chat.constants.chat_intents import ChatIntent
from src.modules.chat.constants.chat_operations import ChatOperation
from src.modules.chat.constants.knowledge_sources import KnowledgeSource
from src.modules.chat.schemas.intent_result import IntentResult


logger = logging.getLogger(__name__)


class IntentDetector:
    """
    Generic semantic intent detector.

    Responsibilities
    ----------------
    1. Understand the user's request.
    2. Determine the user's intent.
    3. Determine the requested operation.
    4. Determine which knowledge sources may be required.
    5. Extract entities and filters.
    6. Respect explicit application scopes.

    This class does NOT:
        - search documents
        - search repositories
        - query databases
        - search the web
        - access Google Drive
        - inspect images
        - generate the final answer

    Those responsibilities belong to downstream knowledge
    connectors and the AI response pipeline.

    Important
    ---------
    The detector does not contain question-specific keyword rules.

    The LLM receives the currently supported capabilities dynamically.
    Therefore adding a new source/operation/intent does not require
    modifying this class.
    """

    def __init__(
        self,
        *,
        provider: str | None = None,
        model: str | None = None,
    ) -> None:
        self.provider = provider
        self.model = model

    # ==========================================================
    # Public API
    # ==========================================================

    async def detect(
        self,
        question: str,
        *,
        context: str | None = None,
        document_ids: list[int] | None = None,
        image_ids: list[int] | None = None,
        repository_id: str | None = None,
        database_connection_id: str | None = None,
    ) -> IntentResult:
        """
        Classify the user's request.

        The classification is semantic and capability-driven.

        Explicit application scopes are authoritative and are
        applied after LLM classification.
        """

        question = (question or "").strip()

        if not question:
            return self._unknown(
                "The user request is empty."
            )

        capabilities = self._capabilities()

        classification_input = self._build_classification_input(
            question=question,
            context=context,
            capabilities=capabilities,
            document_ids=document_ids,
            image_ids=image_ids,
            repository_id=repository_id,
            database_connection_id=database_connection_id,
        )

        logger.info(
            "Intent detection started."
        )

        try:
            provider = ProviderFactory.get_provider(
                self.provider or settings.ai.DEFAULT_PROVIDER,
            )

            # Do not use str.format() here. INTENT_SYSTEM_PROMPT contains
            # JSON examples with literal braces, which would be interpreted
            # as format fields and can raise KeyError.
            prompt = (
                INTENT_SYSTEM_PROMPT
                .replace(
                    "{intents}",
                    ", ".join(capabilities["intents"]),
                )
                .replace(
                    "{operations}",
                    ", ".join(capabilities["operations"]),
                )
                .replace(
                    "{sources}",
                    ", ".join(capabilities["sources"]),
                )
            )

            response = await provider.generate(
                messages=[
                    {
                        "role": "system",
                        "content": prompt,
                    },
                    {
                        "role": "user",
                        "content": classification_input,
                    },
                ],
                model=self.model or settings.ai.GROQ_MODEL,
                temperature=0.0,
                max_tokens=1024,
            )

            response = (
                response
                if isinstance(response, str)
                else response.get("answer", "")
            )

            logger.debug(
                "Intent detector response: %s",
                response,
            )

            result = self._parse_response(response)

            result = self._apply_explicit_scope(
                result=result,
                document_ids=document_ids,
                image_ids=image_ids,
                repository_id=repository_id,
                database_connection_id=database_connection_id,
            )

            logger.info(
                (
                    "Intent detection completed | "
                    "intent=%s | operation=%s | "
                    "sources=%s | confidence=%.3f"
                ),
                result.intent.value,
                result.operation.value,
                [
                    source.value
                    for source in result.sources
                ],
                result.confidence,
            )

            return result

        except Exception as exc:
            logger.exception(
                "Semantic intent detection failed."
            )

            return self._fallback(
                question=question,
                context=context,
                document_ids=document_ids,
                image_ids=image_ids,
                repository_id=repository_id,
                database_connection_id=database_connection_id,
                error=exc,
            )

    # ==========================================================
    # Capability Discovery
    # ==========================================================

    @staticmethod
    def _capabilities() -> dict[str, list[str]]:
        """
        Build the capabilities dynamically from the enums.

        No question-specific knowledge exists here.
        """

        return {
            "intents": [
                member.value
                for member in ChatIntent
            ],
            "operations": [
                member.value
                for member in ChatOperation
            ],
            "sources": [
                member.value
                for member in KnowledgeSource
                if member != KnowledgeSource.UNKNOWN
            ],
        }

    # ==========================================================
    # Classification Input
    # ==========================================================

    @staticmethod
    def _build_classification_input(
        *,
        question: str,
        context: str | None,
        capabilities: dict[str, list[str]],
        document_ids: list[int] | None,
        image_ids: list[int] | None,
        repository_id: str | None,
        database_connection_id: str | None,
    ) -> str:
        """
        Build a generic semantic classification request.

        The detector does not interpret the question itself.
        It only provides the LLM with the request, context,
        available capabilities and explicit scopes.
        """

        payload: dict[str, Any] = {
            "request": question,
            "context": context or "",
            "available_capabilities": capabilities,
            "explicit_scope": {
                "document_ids": document_ids or [],
                "image_ids": image_ids or [],
                "repository_id": repository_id,
                "database_connection_id": database_connection_id,
            },
        }

        return json.dumps(
            payload,
            ensure_ascii=False,
            default=str,
        )

    # ==========================================================
    # Scope Enforcement
    # ==========================================================

    @staticmethod
    def _apply_explicit_scope(
        *,
        result: IntentResult,
        document_ids: list[int] | None,
        image_ids: list[int] | None,
        repository_id: str | None,
        database_connection_id: str | None,
    ) -> IntentResult:
        """
        Apply scopes selected by the application.

        Explicit UI/application state has higher authority than
        semantic classification.
        """

        sources = list(
            result.sources or []
        )

        if document_ids:
            if KnowledgeSource.FILE not in sources:
                sources.append(
                    KnowledgeSource.FILE
                )

        if image_ids:
            if KnowledgeSource.MEDIA not in sources:
                sources.append(
                    KnowledgeSource.MEDIA
                )

        if repository_id:
            if KnowledgeSource.REPOSITORY not in sources:
                sources.append(
                    KnowledgeSource.REPOSITORY
                )

        if database_connection_id:
            if KnowledgeSource.DATABASE not in sources:
                sources.append(
                    KnowledgeSource.DATABASE
                )

        metadata = dict(
            result.metadata or {}
        )

        metadata.update(
            {
                "explicit_scope": {
                    "document_ids": document_ids or [],
                    "image_ids": image_ids or [],
                    "repository_id": repository_id,
                    "database_connection_id": database_connection_id,
                },
                "scope_applied": bool(
                    document_ids
                    or image_ids
                    or repository_id
                ),
            }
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
            metadata=metadata,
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
        data = self._parse_json(response)

        if not data:
            raise ValueError(
                "Intent detector returned invalid JSON."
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
        """
        Accept normal JSON, fenced JSON or JSON embedded
        in additional model text.
        """

        if not response:
            return None

        text = response.strip()

        # ------------------------------------------------------
        # Direct JSON
        # ------------------------------------------------------

        try:
            value = json.loads(text)

            if isinstance(value, dict):
                return value

        except json.JSONDecodeError:
            pass

        # ------------------------------------------------------
        # Markdown fenced JSON
        # ------------------------------------------------------

        if "```" in text:
            cleaned = (
                text
                .replace("```json", "")
                .replace("```JSON", "")
                .replace("```", "")
                .strip()
            )

            try:
                value = json.loads(cleaned)

                if isinstance(value, dict):
                    return value

            except json.JSONDecodeError:
                pass

        # ------------------------------------------------------
        # JSON embedded in text
        # ------------------------------------------------------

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
                value = json.loads(candidate)

                if isinstance(value, dict):
                    return value

            except json.JSONDecodeError:
                pass

        return None

    # ==========================================================
    # Enum Conversion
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
    # Source Conversion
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

        result: list[KnowledgeSource] = []

        for item in value:
            source = IntentDetector._enum(
                KnowledgeSource,
                item,
                KnowledgeSource.UNKNOWN,
            )

            if (
                source != KnowledgeSource.UNKNOWN
                and source not in result
            ):
                result.append(source)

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

            text = str(item).strip()

            if text:
                result.append(text)

        return result

    @staticmethod
    def _dict(
        value: Any,
    ) -> dict[str, Any]:
        if isinstance(value, dict):
            return dict(value)

        return {}

    @staticmethod
    def _confidence(
        value: Any,
    ) -> float:
        try:
            confidence = float(value)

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
    # Generic Failure Fallback
    # ==========================================================

    @staticmethod
    def _fallback(
        *,
        question: str,
        context: str | None,
        document_ids: list[int] | None,
        image_ids: list[int] | None,
        repository_id: str | None,
        database_connection_id: str | None,
        error: Exception,
    ) -> IntentResult:
        """
        Safe fallback when the semantic classifier is unavailable.

        IMPORTANT:

        This fallback intentionally does NOT attempt to guess the
        source from keywords.

        Guessing would make the system brittle and would reintroduce
        the hardcoded behavior we are removing.

        Explicit application scopes are still respected.
        """

        sources: list[KnowledgeSource] = []

        if document_ids:
            sources.append(
                KnowledgeSource.FILE
            )

        if image_ids:
            sources.append(
                KnowledgeSource.MEDIA
            )

        if repository_id:
            sources.append(
                KnowledgeSource.REPOSITORY
            )

        if database_connection_id:
            sources.append(
                KnowledgeSource.DATABASE
            )

        metadata = {
            "fallback": True,
            "fallback_strategy": "safe",
            "classifier_error": type(error).__name__,
            "classifier_available": False,
        }

        if context:
            metadata["context_available"] = True

        return IntentResult(
            intent=(
                ChatIntent.KNOWLEDGE
                if sources
                else ChatIntent.CONVERSATION
            ),
            operation=(
                ChatOperation.READ
                if sources
                else ChatOperation.UNKNOWN
            ),
            sources=sources,
            entities=[],
            filters={},
            metadata=metadata,
            confidence=0.0,
            reason=(
                "Semantic intent classification was unavailable. "
                "Only explicit application scopes were applied."
            ),
        )

    # ==========================================================
    # Unknown
    # ==========================================================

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