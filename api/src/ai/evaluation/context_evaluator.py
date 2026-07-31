from dataclasses import dataclass

from src.ai.providers.provider_factory import ProviderFactory
from src.core.config import settings
MIN_CONTEXT_LENGTH = 100

@dataclass(slots=True)
class ContextEvaluationResult:
    """
    Result of evaluating retrieved context.
    """

    needs_web_search: bool
    reason: str


class ContextEvaluator:
    """
    Evaluates whether the retrieved document context is
    sufficient to answer the user's question.

    Returns:
        needs_web_search = False
            Document context is sufficient.

        needs_web_search = True
            Document context is missing or incomplete.
    """

    async def evaluate(
        self,
        *,
        question: str,
        context: str,
        provider: str | None = None,
        model: str | None = None,
    ) -> ContextEvaluationResult:

        # No context at all -> definitely search the web

        if len(context.strip()) < MIN_CONTEXT_LENGTH:
            return ContextEvaluationResult(
                needs_web_search=True,
                reason="Retrieved context is too small.",
            )

        prompt = f"""
You are an enterprise retrieval evaluator.

Your task is NOT to answer the user's question.

Your task is ONLY to determine whether the retrieved document context contains
enough information to completely answer the user's question.

Question:
{question}

Retrieved Context:
{context}

Instructions:

- Reply YES if the retrieved context completely answers the question.
- Reply NO if:
  - important information is missing,
  - the answer is incomplete,
  - the context is only partially relevant,
  - the answer requires newer or external information.

Reply with ONLY one word:

YES
or

NO
"""

        llm = ProviderFactory.get_provider(
            provider or settings.ai.DEFAULT_PROVIDER,
        )

        response = await llm.generate(
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            model=model or settings.ai.GROQ_MODEL,
            temperature=0,
            max_tokens=5,
        )

        if isinstance(response, str):
            answer = response.strip().upper()
        else:
            answer = response.get("answer", "").strip().upper()

        answer = answer.strip().upper()

        needs_web = answer.startswith("NO")

        return ContextEvaluationResult(
            needs_web_search=needs_web,
            reason="Document context is incomplete."
            if needs_web
            else "Document context is sufficient.",
        )