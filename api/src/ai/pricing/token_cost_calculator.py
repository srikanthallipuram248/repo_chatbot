from decimal import Decimal


class TokenCostCalculator:
    """
    Calculates AI request cost based on provider and model.
    """

    # Price per 1M tokens
    PRICING = {
        "groq": {
            "llama-3.3-70b-versatile": {
                "input": Decimal("0.59"),
                "output": Decimal("0.79"),
            },
        },
        "openai": {},
        "gemini": {},
        "ollama": {},
    }

    @classmethod
    def calculate(
        cls,
        *,
        provider: str,
        model: str,
        prompt_tokens: int,
        completion_tokens: int,
    ) -> Decimal:

        provider_prices = cls.PRICING.get(provider)

        if not provider_prices:
            return Decimal("0")

        model_prices = provider_prices.get(model)

        if not model_prices:
            return Decimal("0")

        input_cost = (
            Decimal(prompt_tokens)
            / Decimal(1_000_000)
        ) * model_prices["input"]

        output_cost = (
            Decimal(completion_tokens)
            / Decimal(1_000_000)
        ) * model_prices["output"]

        return (input_cost + output_cost).quantize(
            Decimal("0.000001")
        )