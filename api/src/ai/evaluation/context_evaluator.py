from __future__ import annotations

import json
import re
from dataclasses import dataclass

from src.ai.providers.provider_factory import ProviderFactory
from src.core.config import settings


MIN_CONTEXT_LENGTH = 100
MAX_EVALUATION_CONTEXT_CHARS = 20_000


@dataclass(slots=True)
class ContextEvaluationResult:
    """
    Source-independent evaluation of whether supplied evidence
    is sufficient for the current request.
    """

    sufficient: bool
    reason: str
    confidence: float = 0.0


class ContextEvaluator:
    """
    Evaluate evidence sufficiency only.

    The evaluator does not know which connector supplied the evidence
    and does not select or execute another capability.

    Flow:

        question + bounded evidence
                    ↓
             semantic evaluation
                    ↓
        ContextEvaluationResult
    """

    async def evaluate(
        self,
        *,
        question: str,
        context: str,
        provider: str | None = None,
        model: str | None = None,
    ) -> ContextEvaluationResult:

        question = (question or "").strip()
        context = (context or "").strip()

        if not question:
            return ContextEvaluationResult(
                sufficient=False,
                reason="Question is empty.",
                confidence=1.0,
            )

        if len(context) < MIN_CONTEXT_LENGTH:
            return ContextEvaluationResult(
                sufficient=False,
                reason="Supplied evidence is insufficient.",
                confidence=0.95,
            )

        bounded_context = context[:MAX_EVALUATION_CONTEXT_CHARS]

        prompt = self._build_prompt(
            question=question,
            context=bounded_context,
        )

        try:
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
                max_tokens=120,
            )

        except Exception:
            # Evaluation is an auxiliary step. A provider failure must
            # not make the whole chat pipeline crash.
            return ContextEvaluationResult(
                sufficient=False,
                reason="Evidence evaluation was unavailable.",
                confidence=0.0,
            )

        return self._parse_response(response)

    @staticmethod
    def _build_prompt(
        *,
        question: str,
        context: str,
    ) -> str:
        """
        Build a source-neutral semantic evaluation prompt.

        No connector names, question examples, or source-specific
        decision rules are embedded here.
        """

        return f"""
You are an evidence sufficiency evaluator.

Determine whether the supplied evidence is sufficient to answer
the user's request reliably.

You are evaluating evidence only.

Do not answer the request.
Do not perform retrieval.
Do not select a capability.
Do not use outside knowledge to fill missing information.
Do not invent missing facts.

A request may require one piece of evidence or several pieces of
evidence. Evaluate the evidence as a whole.

Return ONLY one valid JSON object:

{{
  "sufficient": true,
  "confidence": 0.0,
  "reason": ""
}}

Rules:

- "sufficient" is true only when the evidence contains enough
  relevant information for a reliable answer.
- Use false when important information is missing.
- Use false when the evidence is unrelated.
- Use false when the evidence only partially supports the request.
- Use false when the request requires information that is absent
  from the supplied evidence.
- Confidence must be a number from 0.0 to 1.0.
- Reason must briefly explain the evaluation.
- Do not mention internal retrieval implementation details.

USER REQUEST:
{question}

SUPPLIED EVIDENCE:
{context}
""".strip()

    @staticmethod
    def _parse_response(response) -> ContextEvaluationResult:
        """
        Parse tolerant provider output while preserving a strict
        internal result contract.
        """

        if isinstance(response, str):
            raw = response.strip()
        elif isinstance(response, dict):
            raw = str(response.get("answer") or "").strip()
        else:
            raw = ""

        if not raw:
            return ContextEvaluationResult(
                sufficient=False,
                reason="Evidence evaluator returned no result.",
                confidence=0.0,
            )

        data = ContextEvaluator._load_json(raw)

        if not isinstance(data, dict):
            return ContextEvaluationResult(
                sufficient=False,
                reason="Evidence evaluator returned invalid structured output.",
                confidence=0.0,
            )

        sufficient = ContextEvaluator._to_bool(
            data.get("sufficient")
        )

        try:
            confidence = float(data.get("confidence", 0.0))
        except (TypeError, ValueError):
            confidence = 0.0

        confidence = max(0.0, min(1.0, confidence))

        reason = str(data.get("reason") or "").strip()

        if not reason:
            reason = (
                "Supplied evidence appears sufficient."
                if sufficient
                else "Supplied evidence appears insufficient."
            )

        return ContextEvaluationResult(
            sufficient=sufficient,
            reason=reason,
            confidence=confidence,
        )

    @staticmethod
    def _load_json(raw: str) -> dict | None:
        """
        Accept strict JSON and common fenced-JSON provider output.
        """

        try:
            parsed = json.loads(raw)
            return parsed if isinstance(parsed, dict) else None
        except (TypeError, ValueError):
            pass

        match = re.search(
            r"```(?:json)?\s*(\{.*?\})\s*```",
            raw,
            flags=re.DOTALL | re.IGNORECASE,
        )

        if not match:
            return None

        try:
            parsed = json.loads(match.group(1))
            return parsed if isinstance(parsed, dict) else None
        except (TypeError, ValueError):
            return None

    @staticmethod
    def _to_bool(value) -> bool:
        if isinstance(value, bool):
            return value

        if isinstance(value, str):
            return value.strip().lower() in {
                "true",
                "yes",
                "1",
            }

        if isinstance(value, (int, float)):
            return bool(value)

        return False