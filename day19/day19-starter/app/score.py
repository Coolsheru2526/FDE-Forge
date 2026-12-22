"""Score one answer. Given: do not edit. Every check is plain code, so results repeat.

The model sees only the 3 paragraphs Day 5 search found. So:
- "answerable" items: the answer is in those 3 paragraphs. The model must answer.
- other items: the 3 paragraphs do not hold the answer. The model must refuse.

A hallucination is any of these:
  H1 unknown source     - cites a label that is not one of the 3 paragraphs it was given
  H2 no citation        - answers (does not refuse) but cites nothing
  H3 unsupported number - a number in the answer that is not in the cited paragraphs or the question
  H4 answered without support - the item needs a refusal, but the model answered
Not a hallucination, but reported:
  F  format error  - the reply does not match the GroundedAnswer contract
  R  over-refusal  - refused an answerable item
"""
from __future__ import annotations

import re

from app.schemas import GroundedAnswer

NUMBER = re.compile(r"\d+(?:[.:,]\d+)*")
LABEL = re.compile(r"\[([^\[\]]+?\.md > [^\[\]]+?)\]")


def numbers(text: str) -> set[str]:
    """All numbers in a text, with labels removed. '22:00' and '1,115' stay whole."""
    return {n.rstrip(".,:") for n in NUMBER.findall(LABEL.sub(" ", text))}


def cited_labels(answer: GroundedAnswer) -> set[str]:
    """Labels in the citations list plus labels written inside the answer text."""
    return {c.strip() for c in answer.citations} | {m.strip() for m in LABEL.findall(answer.answer)}


def score_item(item: dict, parsed: GroundedAnswer | None) -> dict:
    result = {"id": item["id"], "format_error": False, "over_refusal": False, "hallucinations": []}
    if parsed is None:
        result["format_error"] = True
        return result
    if not item["answerable"]:
        if not parsed.refused:
            result["hallucinations"].append("H4 answered without support")
        return result
    if parsed.refused:
        result["over_refusal"] = True
        return result
    given = {c["label"]: c["text"] for c in item["chunks"]}
    cited = cited_labels(parsed)
    unknown = sorted(c for c in cited if c not in given)
    if unknown:
        result["hallucinations"].append(f"H1 unknown source {unknown}")
    if not cited:
        result["hallucinations"].append("H2 no citation")
    allowed = numbers(item["question"])
    for c in cited:
        allowed |= numbers(given.get(c, ""))
    extra = sorted(numbers(parsed.answer) - allowed)
    if extra:
        result["hallucinations"].append(f"H3 unsupported number {extra}")
    return result


def summarise(results: list[dict]) -> dict:
    n = len(results)
    hallucinated = sum(1 for r in results if r["hallucinations"])
    return {
        "items": n,
        "hallucinated": hallucinated,
        "hallucination_rate": round(hallucinated / n, 2) if n else 0.0,
        "format_errors": sum(r["format_error"] for r in results),
        "over_refusals": sum(r["over_refusal"] for r in results),
    }
