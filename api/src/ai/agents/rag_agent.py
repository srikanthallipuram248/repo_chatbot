from src.ai.prompts.prompt_builder import PromptBuilder

from src.ai.providers.provider_factory import ProviderFactory

from src.ai.tools.document_search_tool import (
    DocumentSearchTool,
)


class RAGAgent():

    @property
    def name(self) -> str:
        return "rag_agent"

    def __init__(self):

        self.search_tool = DocumentSearchTool()

        self.prompt_builder = PromptBuilder()

        self.provider = ProviderFactory.get_provider()

    async def run(
        self,
        *,
        question: str,
        history: list | None = None,
    ) -> dict:

        # -----------------------------------------
        # Search Documents
        # -----------------------------------------

        search_result = await self.search_tool.execute(
            query=question,
        )

        # -----------------------------------------
        # Build Prompt
        # -----------------------------------------

        prompt = self.prompt_builder.build(
            question=question,
            context=search_result["context"],
            history=history,
        )

        # -----------------------------------------
        # Generate Answer
        # -----------------------------------------

        answer = await self.provider.generate(
            messages=prompt["messages"],
        )

        return {
            "answer": answer,
            "sources": search_result["sources"],
        }