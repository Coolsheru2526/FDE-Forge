"""Challenge 2: model routing. Send each question to the cheapest model that is good enough.

The client's rules (from eval/routing_labels.json):
  1. Every question labelled "strong" must go to STRONG_MODEL.
  2. At 10,000 questions a day, the monthly bill must be under BUDGET_PER_MONTH.
Run:  python -m pytest -q -k c2      then   python -m app.cost_report
"""
from __future__ import annotations

import re

CHEAP_MODEL = "claude-haiku-5-5"
STRONG_MODEL = "claude-sonnet-5-5"
BUDGET_PER_MONTH = 200.0
QUESTIONS_PER_DAY = 10_000

# Words that signal judgment: why, advice, cause, consequence.
HARD_WORDS = {"why", "should", "cause", "caused", "happens"}


def route_model(question: str) -> str:
    """C2. Return CHEAP_MODEL or STRONG_MODEL for this question.

    Design your own rule. Read eval/routing_labels.json first: it says which
    questions need the strong model, and why. Use only the question text.
    Sending everything to STRONG_MODEL passes rule 1 but breaks the budget.
    """
    words = re.findall(r"[a-z]+", question.lower())
    if HARD_WORDS & set(words):
        return STRONG_MODEL
    if "and" in words:  # two questions in one
        return STRONG_MODEL
    return CHEAP_MODEL
