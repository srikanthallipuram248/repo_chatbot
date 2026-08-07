from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from src.modules.chat.constants.chat_intents import ChatIntent
from src.modules.chat.constants.chat_operations import ChatOperation
from src.modules.chat.constants.knowledge_sources import KnowledgeSource


@dataclass(slots=True)
class IntentResult:
    """
    Structured interpretation of the user's request.

    This object is produced by the IntentDetector and
    consumed by RetrievalService and AIEngine.

    It is independent of repositories, databases,
    documents, or future connectors.
    """

    # --------------------------------------------------
    # User Goal
    # --------------------------------------------------

    intent: ChatIntent

    operation: ChatOperation

    # --------------------------------------------------
    # Knowledge Sources
    # --------------------------------------------------

    sources: list[KnowledgeSource] = field(
        default_factory=list,
    )

    # --------------------------------------------------
    # Extracted entities
    # --------------------------------------------------

    entities: list[str] = field(
        default_factory=list,
    )

    # --------------------------------------------------
    # Filters
    # --------------------------------------------------

    filters: dict[str, Any] = field(
        default_factory=dict,
    )

    # --------------------------------------------------
    # Extra metadata
    # --------------------------------------------------

    metadata: dict[str, Any] = field(
        default_factory=dict,
    )

    # --------------------------------------------------
    # Confidence
    # --------------------------------------------------

    confidence: float = 0.0

    reason: str = ""

    # --------------------------------------------------
    # Helpers
    # --------------------------------------------------

    def requires_retrieval(self) -> bool:
        """
        Whether the request needs a knowledge lookup.
        """
        return bool(self.sources)

    def uses_source(
        self,
        source: KnowledgeSource,
    ) -> bool:
        """
        Check whether a source is requested.
        """
        return source in self.sources

    def has_entity(self) -> bool:
        """
        Whether named entities were detected.
        """
        return bool(self.entities)

    def has_filters(self) -> bool:
        """
        Whether filters were detected.
        """
        return bool(self.filters)

    def add_source(
        self,
        source: KnowledgeSource,
    ) -> None:

        if source not in self.sources:
            self.sources.append(source)

    def add_entity(
        self,
        entity: str,
    ) -> None:

        entity = entity.strip()

        if entity and entity not in self.entities:
            self.entities.append(entity)