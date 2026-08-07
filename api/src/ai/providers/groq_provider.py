"""
Groq Provider
"""

from __future__ import annotations

import time
from collections.abc import AsyncIterator

from groq import AsyncGroq

from src.ai.providers.base_provider import (
    BaseProvider,
    ChatMessages,
    ProviderResponse,
    UsageInfo,
)
from src.core.config import settings
from src.core.logging import get_logger

logger = get_logger(__name__)


class GroqProvider(BaseProvider):
    """
    Groq LLM Provider.

    Supports
    --------
    - Normal generation
    - Streaming generation
    """

    _client = AsyncGroq(
        api_key=settings.ai.GROQ_API_KEY,
        timeout=settings.ai.LLM_TIMEOUT_SECONDS,
    )

    def __init__(self) -> None:
        self.client = self._client

        logger.info(
            "Groq initialized | model=%s",
            settings.ai.GROQ_MODEL,
        )

    def _resolve_generation_config(
        self,
        *,
        model: str | None,
        temperature: float | None,
        max_tokens: int | None,
    ) -> tuple[str, float, int]:
        """
        Resolve generation configuration using defaults.
        """

        return (
            model or settings.ai.GROQ_MODEL,
            settings.ai.TEMPERATURE if temperature is None else temperature,
            settings.ai.MAX_TOKENS if max_tokens is None else max_tokens,
        )

    def _build_usage(
        self,
        usage: object | None,
    ) -> UsageInfo:
        """
        Build normalized token usage information.
        """

        prompt_tokens = getattr(
            usage,
            "prompt_tokens",
            0,
        )

        completion_tokens = getattr(
            usage,
            "completion_tokens",
            0,
        )

        total_tokens = getattr(
            usage,
            "total_tokens",
            0,
        )

        logger.info(
            ("Groq usage | " "prompt=%d " "completion=%d " "total=%d"),
            prompt_tokens,
            completion_tokens,
            total_tokens,
        )

        return {
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "total_tokens": total_tokens,
            "estimated_cost": 0.0,
        }

    # ==================================================
    # Normal Completion
    # ==================================================

    async def generate(
        self,
        *,
        messages: ChatMessages,
        model: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> ProviderResponse:
        """
        Generate a complete response from Groq.
        """

        model, temperature, max_tokens = self._resolve_generation_config(
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
        )

        if not messages:
            raise ValueError(
                "messages cannot be empty."
            )

        messages = [
            message
            for message in messages
            if message.get("content", "").strip()
        ]

        logger.info(
            "Generating response using Groq | model=%s",
            model,
        )

        started = time.perf_counter()

        try:
            
            logger.info(
                "Calling Groq API | model=%s | messages=%d",
                model,
                len(messages),
            )

            for attempt in range(settings.ai.LLM_MAX_RETRIES + 1):
                try:
                    response = await self.client.chat.completions.create(
                        model=model,
                        messages=messages,
                        temperature=temperature,
                        max_tokens=max_tokens,
                        stream=False,
                    )
                    break

                except Exception:

                    if attempt >= settings.ai.LLM_MAX_RETRIES:
                        raise

                    logger.warning(
                        "Retrying Groq request (%d/%d)",
                        attempt + 1,
                        settings.ai.LLM_MAX_RETRIES,
                    )

        except Exception as exc:
            logger.exception(
                "Groq API failed | model=%s | error=%s",
                model,
                str(exc),
            )
            raise

        logger.info(
            "Groq generation completed in %.2f ms",
            (time.perf_counter() - started) * 1000,
        )

        if not response.choices:

            logger.error("Groq returned no choices.")

            return {
                "answer": "",
                "usage": {
                    "prompt_tokens": 0,
                    "completion_tokens": 0,
                    "total_tokens": 0,
                    "estimated_cost": 0.0,
                },
                "model": model,
                "finish_reason": None,
            }

        choice = response.choices[0]

        # Extract response from Groq
        answer = (
            getattr(
                choice.message,
                "content",
                "",
            )
            or ""
        ).strip()

        # Remove extra blank lines
        answer = self._normalize_answer(answer)

        if not answer:

            logger.warning("Groq returned an empty response.")

        usage = self._build_usage(getattr(response, "usage", None))

        return {
            "answer": answer,
            "usage": usage,
            "model": response.model,
            "finish_reason": choice.finish_reason,
            "metadata": {
                "provider": "groq",
                "model": response.model,
                "temperature": temperature,
                "max_tokens": max_tokens,
                "latency_ms": round(
                    (time.perf_counter() - started) * 1000,
                    2,
                ),
            },
        }

    def _normalize_answer(
        self,
        answer: str,
    ) -> str:

        return "\n\n".join(
            part.strip()
            for part in answer.split("\n\n")
            if part.strip()
        )

    # ==================================================
    # Streaming Completion
    # ==================================================

    async def stream(
        self,
        *,
        messages: ChatMessages,
        model: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> AsyncIterator[str]:
        """
        Stream response tokens from Groq.
        """

        model, temperature, max_tokens = self._resolve_generation_config(
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
        )

        if not messages:
            raise ValueError(
                "messages cannot be empty."
            )

        messages = [
            message
            for message in messages
            if message.get("content", "").strip()
        ]

        logger.info(
            "Streaming response using Groq | model=%s",
            model,
        )

        started = time.perf_counter()

        logger.debug(
            "Prompt messages=%d",
            len(messages),
        )

        try:

            stream = await self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=True,
            )

            async for chunk in stream:

                if not chunk.choices:
                    continue

                delta = chunk.choices[0].delta

                if delta is None:
                    continue

                content = getattr(
                    delta,
                    "content",
                    "",
                )

                if content:
                    yield content

        except Exception as exc:

            logger.exception("Groq streaming failed.")

            raise RuntimeError(f"Groq streaming failed: {exc}") from exc

        logger.info(
            "Groq streaming completed in %.2f ms",
            (time.perf_counter() - started) * 1000,
        )
