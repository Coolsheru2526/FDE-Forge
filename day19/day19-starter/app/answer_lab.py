"""Guided lab C: turn Day 5's top 3 paragraphs into a prompt, and check the reply.

This is the only file in app/ that you edit. Three functions, steps C2 to C4.
Copilot writes each body from a scope-bounded prompt. Run one step's tests with:
    python -m pytest -q -k c2
"""
from __future__ import annotations

import re

from pydantic import ValidationError

from app.schemas import GroundedAnswer


def format_chunks(chunks: list[dict]) -> str:
    """C2. Turn the paragraphs into the text the model reads.

    Each chunk is {"label": "promo_rules.md > Daily Promo", "score": 0.43, "text": "..."}.
    One line per chunk: the label in square brackets, one space, then the text.
    Join the lines with a newline. Do not include the score.
    Example: [promo_rules.md > Daily Promo] Promotion Rules 2015 > Daily Promo: A store-level ...
    No chunks -> "".
    """
    return "\n".join(f"[{c['label']}] {c['text']}" for c in chunks)


def fill_template(template: str, question: str, chunks: list[dict]) -> str:
    """C3. Put the paragraphs and the question into a prompt template.

    Replace every "{chunks}" with format_chunks(chunks) and every "{question}" with question.
    Use str.replace, NOT str.format: templates contain JSON braces like {"answer": ...}.
    Everything else in the template stays exactly as it is.
    """
    return template.replace("{chunks}", format_chunks(chunks)).replace("{question}", question)


def parse_reply(raw: str) -> GroundedAnswer | None:
    """C4. Check the model's reply against the output contract.

    1. Strip spaces and newlines from both ends.
    2. If the reply is wrapped in a markdown fence (```json ... ``` or ``` ... ```), keep only the inside.
    3. Return GroundedAnswer.model_validate_json(text).
    4. If Pydantic raises ValidationError (bad JSON, missing field, wrong type), return None.
    Never raise. Never guess missing fields.
    """
    text = raw.strip()
    fence = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", text, re.S)
    if fence:
        text = fence.group(1)
    try:
        return GroundedAnswer.model_validate_json(text)
    except ValidationError:
        return None
