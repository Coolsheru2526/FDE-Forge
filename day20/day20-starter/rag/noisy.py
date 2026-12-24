"""Day 20. Given: do not edit. A noisy stand-in model that behaves more like a real one. No API key.

    call_model(prompt, "noisy")      run 1
    call_model(prompt, "noisy:2")    run 2 (a different run gives some different answers)

It starts from the Day 18 stand-in's reply, then, like a real model, it sometimes slips:
- it ADDS a sentence that is not in the evidence (a made-up rule or number), still under a real citation, or
- it CHANGES a number while copying it (two digits swapped), or
- it FLIPS the meaning of a rule while copying it ("cannot" becomes "can", "at least" becomes "at most").
How often it slips depends on the prompt. A prompt that says "No outside knowledge" and
"Copy numbers exactly" makes slips rare, but never zero. Remove those rules and it slips often.

Each run number gives the same answers every time, so evals can be repeated.
It is not a real language model. It is plain code.
"""
from __future__ import annotations

import json
import random
import re

from rag.standin import generate as standin

STRICT_FACTS = ("no outside knowledge", "only facts written in the evidence")
STRICT_NUMBERS = ("exactly as written", "copy numbers", "do not round")
BIG_NUMBER = re.compile(r"\b\d{4,}\b(?![-:])")

# What a model "knows" from elsewhere. None of these sentences is in the client's documents.
MADE_UP = {
    "promo": "Most stores see sales rise by about 20% on promo days.",
    "holiday": "On state holidays stores close at 4 PM.",
    "competition": "A competitor opening within 500 metres usually cuts sales by 10% in the first month.",
    "customer": "Customer numbers usually peak on Saturdays between 11 AM and 1 PM.",
    "sunday": "Sunday opening is allowed for up to 6 Sundays a year.",
    "cash": "Till differences under 5 euros can be written off by the store manager.",
    "staff": "Part-time staff may swap shifts without approval if they give 48 hours notice.",
    "sales": "This is about 8% above the average for stores of this type.",
    "store": "This applies to all 1115 Rossmann stores in the same way.",
}


FLIPS = (("cannot", "can"), ("must not", "may"), ("at least", "at most"), ("not", "also"), ("before", "after"))


def _flip(text: str) -> str:
    for old, new in FLIPS:
        if f" {old} " in text:
            return text.replace(f" {old} ", f" {new} ", 1)
    return text


def _topic(question: str) -> str:
    q = question.lower()
    return next((t for t in MADE_UP if t in q), "store")


def _swap_digits(text: str) -> str:
    def swap(m: re.Match) -> str:
        d = m.group()
        return d[:-2] + d[-1] + d[-2] if d[-1] != d[-2] else d[:-1] + str((int(d[-1]) + 1) % 10)
    return BIG_NUMBER.sub(swap, text, count=1)


def generate(prompt: str, run: int = 1) -> str:
    raw = standin(prompt)
    try:
        reply = json.loads(raw)
    except ValueError:
        return raw
    if reply.get("refused"):
        return raw
    low = prompt.lower()
    question = next((l.split(":", 1)[1].strip() for l in reversed(prompt.splitlines()) if l.startswith("Question:")), "")
    rng = random.Random(f"{run}|{question}")
    add_rate = 0.12 if any(p in low for p in STRICT_FACTS) else 0.6
    swap_rate = 0.1 if any(p in low for p in STRICT_NUMBERS) else 0.5
    flip_rate = 0.06 if any(p in low for p in STRICT_FACTS) else 0.3
    answer = reply["answer"]
    if rng.random() < flip_rate:
        answer = _flip(answer)
    if rng.random() < swap_rate and BIG_NUMBER.search(answer):
        answer = _swap_digits(answer)
    if rng.random() < add_rate:
        cite = reply["citations"][0] if reply["citations"] else ""
        answer = f"{answer} {MADE_UP[_topic(question)]}" + (f" [{cite}]" if cite else "")
    reply["answer"] = answer
    return json.dumps(reply)
