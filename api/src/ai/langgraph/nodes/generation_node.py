from __future__ import annotations

import time
from typing import Any

from src.ai.langgraph.state import GraphState
from src.ai.prompts.prompt_builder import PromptBuilder
from src.ai.providers.provider_factory import ProviderFactory
from src.core.logging import get_logger


logger = get_logger(__name__)


class GenerationNode:
    """
    Generic LangGraph generation node.

    Responsible only for:

        GraphState
            ↓
        PromptBuilder
            ↓
        AI Provider
            ↓
        Updated GraphState

    Knowledge retrieval happens before this node.
    """

    def __init__(
        self,
        prompt_builder: PromptBuilder | None = None,
    ) -> None:
        self.prompt_builder = (
            prompt_builder
            or PromptBuilder()
        )

    # =========================================================
    # Node
    # =========================================================

    async def __call__(
        self,
        state: GraphState,
    ) -> GraphState:
        """
        Generate an answer from the prepared state.
        """

        question = self._question(
            state
        )

        if not question:
            logger.warning(
                "Generation received empty question."
            )

            state["answer"] = ""
            return state

        context = str(
            state.get("context")
            or ""
        ).strip()

        history = (
            state.get("history")
            or []
        )

        logger.info(
            "Generation started | "
            "provider=%s model=%s context_chars=%d",
            state.get("provider"),
            state.get("model"),
            len(context),
        )

        # -----------------------------------------------------
        # Build Prompt
        # -----------------------------------------------------

        prompt = self.prompt_builder.build(
            question=question,
            context=context,
            history=history,
        )

        messages = prompt.get(
            "messages",
            [],
        )

        if not messages:
            raise RuntimeError(
                "PromptBuilder returned no messages."
            )

        # -----------------------------------------------------
        # Generate
        # -----------------------------------------------------

        result = await self._generate(
            state=state,
            messages=messages,
        )

        # -----------------------------------------------------
        # Update State
        # -----------------------------------------------------

        return self._update_state(
            state=state,
            result=result,
        )

    # =========================================================
    # Provider
    # =========================================================

    async def _generate(
        self,
        *,
        state: GraphState,
        messages: list[Any],
    ) -> Any:
        """
        Execute the configured AI provider.
        """

        provider = ProviderFactory.get_provider(
            state.get("provider")
        )

        started = time.perf_counter()

        try:
            result = await provider.generate(
                messages=messages,
                model=state.get("model"),
                temperature=state.get(
                    "temperature",
                    0.2,
                ),
                max_tokens=state.get(
                    "max_tokens",
                    2048,
                ),
            )

        except Exception:
            logger.exception(
                "AI provider generation failed."
            )
            raise

        logger.info(
            "Generation completed | latency_ms=%.2f",
            (
                time.perf_counter()
                - started
            )
            * 1000,
        )

        return result

    # =========================================================
    # State
    # =========================================================

    @staticmethod
    def _update_state(
        *,
        state: GraphState,
        result: Any,
    ) -> GraphState:
        """
        Normalize provider output into GraphState.
        """

        if isinstance(
            result,
            str,
        ):
            state["answer"] = result.strip()
            state["usage"] = {}
            return state

        if not isinstance(
            result,
            dict,
        ):
            raise RuntimeError(
                "AI provider returned an unsupported response."
            )

        state["answer"] = str(
            result.get("answer")
            or ""
        ).strip()

        state["usage"] = (
            result.get("usage")
            or {}
        )

        metadata = result.get(
            "metadata"
        )

        if isinstance(
            metadata,
            dict,
        ):
            current = (
                state.get("metadata")
                or {}
            )

            state["metadata"] = {
                **current,
                **metadata,
            }

        return state

    # =========================================================
    # Helpers
    # =========================================================

    @staticmethod
    def _question(
        state: GraphState,
    ) -> str:
        value = state.get(
            "question"
        )

        return (
            str(value).strip()
            if value
            else ""
        )