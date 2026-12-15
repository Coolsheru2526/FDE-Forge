"""Challenge 1: a token cost calculator for the store assistant.

You fill 4 functions: C1a to C1d. estimate_tokens() is given.
Prices live in config/prices.json, never in code.
Run one step's tests with:  python -m pytest -q -k c1a
"""
from __future__ import annotations

import json
import math
from pathlib import Path

PRICES = json.loads((Path(__file__).parent.parent / "config" / "prices.json").read_text(encoding="utf-8"))
MODELS = PRICES["models"]


def estimate_tokens(text: str) -> int:
    """Given (Day 5). About 4 characters of English = 1 token. Rounded up."""
    return math.ceil(len(text) / 4)


def query_cost(input_tokens: int, output_tokens: int, model: str) -> float:
    """C1a. Cost of ONE call in US dollars.

    input_tokens / 1,000,000 x the model's input_per_mtok
    + output_tokens / 1,000,000 x the model's output_per_mtok
    Read the prices from MODELS[model]. Unknown model -> raise ValueError.
    """
    if model not in MODELS:
        raise ValueError(f"Unknown model: {model}")
    price = MODELS[model]
    return (input_tokens / 1_000_000 * price["input_per_mtok"]
            + output_tokens / 1_000_000 * price["output_per_mtok"])


def cost_per_1000(input_tokens: int, output_tokens: int, model: str) -> float:
    """C1b. Cost of 1,000 calls of this size. Round to 2 decimals."""
    return round(1000 * query_cost(input_tokens, output_tokens, model), 2)


def monthly_cost(cost_per_query: float, questions_per_day: int, days: int = 30) -> float:
    """C1c. The monthly bill: cost per query x questions per day x days. Round to 2 decimals."""
    return round(cost_per_query * questions_per_day * days, 2)


def fits_context(input_tokens: int, max_output_tokens: int, model: str) -> bool:
    """C1d. True if input tokens + the most output we allow fit in MODELS[model]["context_tokens"].
    Exactly equal still fits. Unknown model -> raise ValueError."""
    if model not in MODELS:
        raise ValueError(f"Unknown model: {model}")
    return input_tokens + max_output_tokens <= MODELS[model]["context_tokens"]
