"""
Generic LLM query rewriter.

Used to improve retrieval queries when the initial
search produces weak or insufficient evidence.
"""

from __future__ import annotations

import logging

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq

from src.core.config import settings


logger = logging.getLogger(__name__)


class QueryRewriter:
    """
    Converts a user query into a retrieval-friendly query.

    The original user question is never replaced permanently.
    The rewritten query is used only for retrieval.
    """

    _PROMPT = """
You are an enterprise search query optimizer.

Rewrite the user's question into a concise search query.

Rules:
- Preserve the original meaning.
- Correct obvious spelling mistakes.
- Preserve technical names, product names, identifiers and code terms.
- Remove conversational filler.
- Do not answer the question.
- Do not invent information.
- Do not add facts.
- Return only the rewritten search query.

User question:
{question}

Conversation context:
{context}
""".strip()

    def __init__(self) -> None:
        self.llm = ChatGroq(
            api_key=settings.ai.GROQ_API_KEY,
            model=settings.ai.GROQ_MODEL,
            temperature=0,
        )

        self.chain = (
            ChatPromptTemplate.from_template(
                self._PROMPT
            )
            | self.llm
            | StrOutputParser()
        )

    async def rewrite(
        self,
        query: str,
        *,
        context: str | None = None,
    ) -> str:

        query = (query or "").strip()

        if not query:
            return ""

        try:
            result = await self.chain.ainvoke(
                {
                    "question": query,
                    "context": (context or "").strip(),
                }
            )

            rewritten = str(result).strip()

            if not rewritten:
                return query

            return rewritten

        except Exception:
            logger.exception(
                "Query rewriting failed; using original query."
            )

            return query


query_rewriter = QueryRewriter()