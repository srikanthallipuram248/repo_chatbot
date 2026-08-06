import time

from src.ai.langgraph.state import GraphState
from src.ai.prompts.prompt_builder import PromptBuilder
from src.ai.providers.provider_factory import ProviderFactory
from src.core.logging import get_logger
from src.modules.web_search.schemas.web_search_request import (
    WebSearchRequest,
)
from src.modules.web_search.services.web_search_service import (
    WebSearchService,
)

logger = get_logger(__name__)


class GenerationNode:
    """
    LangGraph generation node.

    Responsibilities
    ----------------
    - Optional web search
    - Build prompt
    - Select provider
    - Generate AI response
    """

    _prompt_builder = PromptBuilder()
    _web_search_service = WebSearchService()

    def __init__(self):
        self.prompt_builder = self._prompt_builder
        self.web_search_service = self._web_search_service

    async def __call__(
        self,
        state: GraphState,
    ) -> GraphState:

        question = state.get("question", "").strip()

        if not question:
            logger.warning("Received empty question.")
            return state

        logger.info(
            "Generation started | provider=%s model=%s",
            state["provider"],
            state["model"],
        )

        # --------------------------------------------------
        # Optional Web Search
        # --------------------------------------------------

        if (
            state.get("web_search", False)
            and not state.get("context")
        ):
            await self._perform_web_search(state)

        # --------------------------------------------------
        # Build Prompt
        # --------------------------------------------------

        # --------------------------------------------------
        # Detect retrieved knowledge types
        # --------------------------------------------------

        knowledge_types = sorted(
            {
                source.get("knowledge_type", "document")
                for source in state.get("sources", [])
                if source.get("knowledge_type")
            }
        )

        prompt = self.prompt_builder.build(
            question=question,
            context=state["context"],
            history=state["history"],
        )

        if knowledge_types:

            prompt["messages"].insert(
                1,
                {
                    "role": "system",
                    "content": (
                        "Retrieved Knowledge Types: "
                        + ", ".join(knowledge_types)
                        + ". Use this information to determine "
                        "how to interpret the retrieved context."
                    ),
                },
            )
        
        logger.debug(
            "Prompt built | history=%d | context_chars=%d | knowledge=%s",
            len(state["history"]),
            len(state["context"]),
            ", ".join(knowledge_types)
            if knowledge_types
            else "general",
        )

        # --------------------------------------------------
        # Select Provider
        # --------------------------------------------------

        result = await self._generate_response(
            state=state,
            messages=prompt["messages"],
        )

        # --------------------------------------------------
        # Backward Compatibility
        # --------------------------------------------------

        return self._update_state_from_provider_response(
            state=state,
            result=result,
        )

    async def _perform_web_search(
        self,
        state: GraphState,
    ) -> None:
        """
        Perform web search when local context is unavailable.
        """

        logger.info("Performing web search.")

        started = time.perf_counter()

        try:

            response = await self.web_search_service.search(
                WebSearchRequest(
                    query=state["question"],
                )
            )

        except Exception:

            logger.exception(
                "Web search failed."
            )

            return

        logger.info(
            "Web search completed | results=%d | %.2f ms",
            len(response.results),
            (time.perf_counter() - started) * 1000,
        )

        if not response.success:
            return

        context_parts = []

        if response.answer:
            context_parts.append(response.answer)

        existing_urls = {
            source.get("url")
            for source in state["sources"]
            if source.get("url")
        }

        for result in response.results:

            context_parts.append(result.content)

            if result.url not in existing_urls:

                state["sources"].append(
                    {
                        "title": result.title,
                        "url": result.url,
                        "type": "web",
                        "knowledge_type": "web",
                    }
                )

        existing_context = state.get(
            "context",
            "",
        ).strip()

        web_context = "\n\n".join(context_parts).strip()

        if existing_context and web_context:

            state["context"] = (
                existing_context
                + "\n\n===== WEB SEARCH =====\n\n"
                + web_context
            )

        elif web_context:

            state["context"] = web_context
        state["documents_found"] = bool(state["context"])

    async def _generate_response(
        self,
        *,
        state: GraphState,
        messages: list,
    ):
        """
        Generate response using configured AI provider.
        """

        provider = ProviderFactory.get_provider(
            state["provider"],
        )

        generation_started = time.perf_counter()

        try:

            result = await provider.generate(
                messages=messages,
                model=state["model"],
                temperature=state["temperature"],
                max_tokens=state["max_tokens"],
            )

        except Exception:

            logger.exception(
                "Provider generation failed."
            )

            raise

        logger.info(
            "Generation completed in %.2f ms",
            (time.perf_counter() - generation_started) * 1000,
        )

        return result

    def _update_state_from_provider_response(
        self,
        *,
        state: GraphState,
        result,
    ) -> GraphState:
        """
        Update graph state from provider response.
        """

        if isinstance(result, str):

            state["answer"] = result.strip()
            state["usage"] = {}

            return state

        if not isinstance(result, dict):
            raise RuntimeError(
                "Invalid provider response."
            )

        state["answer"] = (
            result.get("answer") or ""
        ).strip()

        state["usage"] = (
            result.get("usage") or {}
        )
        
        state["metadata"] = (
            result.get("metadata")
            or state.get("metadata", {})
        )

        return state