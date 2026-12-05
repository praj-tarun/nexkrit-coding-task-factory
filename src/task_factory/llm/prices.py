"""List prices used to cost every model call, in US dollars per million tokens.

Read on 2026-11-21 from https://developers.openai.com/api/docs/pricing (standard tier, requests of up
to 272,000 input tokens). A model that is not in this table cannot be called: without a price the
spending cap cannot be enforced.
"""

from __future__ import annotations

from dataclasses import dataclass

# Above this many input tokens some models bill at a higher rate. The adapter refuses such requests.
LONG_CONTEXT_TOKENS = 272_000


@dataclass(frozen=True)
class Price:
    input: float
    cached_input: float
    output: float


PRICES: dict[str, Price] = {
    "gpt-6.2-sol": Price(2.00, 0.10, 10.00),
    "gpt-6.2-astra": Price(8.00, 0.40, 40.00),
    "gpt-6.1-sol": Price(2.00, 0.10, 10.00),
    "gpt-6.1-terra": Price(1.00, 0.05, 5.00),
    "gpt-6-sol": Price(2.00, 0.20, 10.00),
    "gpt-6-luna": Price(0.10, 0.01, 0.50),
    "gpt-5.6-luna": Price(0.20, 0.02, 1.20),
    "gpt-5.4-mini": Price(0.75, 0.075, 4.50),
    "gpt-5.4-nano": Price(0.20, 0.02, 1.25),
    "gpt-5-mini": Price(0.25, 0.025, 2.00),
    # Google Gemini, read on 2026-12-05 from https://aistudio.google.com/docs/pricing (paid tier, prompts up to
    # 200,000 tokens; 3.8 Flash at its price until 31 Dec 2026). Used by the reviewer panel (decision 4).
    "gemini-3.8-flash": Price(0.75, 0.075, 3.75),
    "gemini-3.5-flash-lite": Price(0.30, 0.03, 2.50),
    "gemini-3.1-pro-preview": Price(2.00, 0.20, 12.00),
    "gemini-4-hydrogen": Price(1.50, 0.075, 7.50),
}


def price_of(model: str) -> Price:
    try:
        return PRICES[model]
    except KeyError:
        raise KeyError(f"no price on file for model '{model}'; add it to llm/prices.py before calling it") from None


def cost_usd(model: str, input_tokens: int, output_tokens: int, cached_tokens: int = 0) -> float:
    p = price_of(model)
    fresh = max(0, input_tokens - cached_tokens)
    return round((fresh * p.input + cached_tokens * p.cached_input + output_tokens * p.output) / 1_000_000, 6)
