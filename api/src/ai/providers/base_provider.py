"""
Base interface for all LLM providers.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator
from typing import TypedDict


# ==========================================================
# Common Types
# ==========================================================

ChatMessage = dict[str, str]
ChatMessages = list[ChatMessage]


class UsageInfo(TypedDict, total=False):
    """
    Token usage information returned by providers.
    """

    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    estimated_cost: float


class ProviderResponse(TypedDict, total=False):
    """
    Standard response returned by every LLM provider.
    """

    answer: str
    usage: UsageInfo
    model: str
    finish_reason: str


class BaseProvider(ABC):
    """
    Base interface for all Large Language Model providers.

    Every provider (Groq, OpenAI, Azure OpenAI, Gemini,
    Ollama, Claude, etc.) must implement this interface.
    """

    @abstractmethod
    async def generate(
        self,
        *,
        messages: ChatMessages,
        model: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> ProviderResponse:
        """
        Generate a complete AI response.

        Returns
        -------
        ProviderResponse
        """
        raise NotImplementedError

    @abstractmethod
    async def stream(
        self,
        *,
        messages: ChatMessages,
        model: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> AsyncIterator[str]:
        """
        Stream response tokens.
        """
        raise NotImplementedError