"""Day 20, Challenge B: the eval suite. Three scores for every answer, with no API key.

Stage E2 Score. These are small, plain-code versions of the three RAGAS scores:

  faithfulness       share of the answer's claims that the evidence supports    (catches made-up facts)
  answer relevance   how close the answer's words are to the question's words   (catches off-topic answers)
  context precision  are the right chunks found, and found near the top?        (catches bad search)

Real RAGAS asks an LLM to split claims and judge them. We use word overlap instead,
so every run gives the same number and needs no key. The trainer shows real RAGAS as a demo.
"""
from __future__ import annotations

import math
import re
from collections import Counter

from app.retrieve import STOPWORDS, _stem
from rag.pipeline import LABEL, numbers

SENTENCE_END = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9])")
SUPPORT = 0.6   # a claim is supported when at least 60% of its words are in the evidence


def words(text: str) -> list[str]:
    """Given. The content words of a text: lower case, stemmed, no stop words, no bare numbers."""
    return [_stem(w) for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOPWORDS and not w.isdigit()]


# ---------- Challenge B ----------

def claims(answer_text: str) -> list[str]:
    """B1. Split an answer into claims: one claim per sentence, with [citation labels] taken out.

    Sentences with no content words (for example a lone label) are not claims.
    """
    # Challenge B: your code goes here
    raise NotImplementedError("B1")


def claim_supported(claim: str, evidence: list[dict]) -> bool:
    """B2. True when the evidence supports this claim.

    Two checks, both must hold:
    1. every number in the claim appears in the evidence text, and
    2. at least SUPPORT (60%) of the claim's content words appear in the evidence text.
    """
    # Challenge B: your code goes here
    raise NotImplementedError("B2")


def faithfulness(answer_text: str, evidence: list[dict]) -> tuple[float | None, list[str]]:
    """B3a. (score, unsupported claims). Score = supported claims / all claims. None when there are no claims."""
    # Challenge B: your code goes here
    raise NotImplementedError("B3a")


def answer_relevance(question: str, answer_text: str) -> float:
    """B3b. Cosine similarity of the word counts of the question and the answer (Day 5 toy embedder idea)."""
    # Challenge B: your code goes here
    raise NotImplementedError("B3b")


def context_precision(evidence: list[dict], expect: list[dict]) -> float | None:
    """B3c. RAGAS context precision. None when the golden question expects no evidence.

    Go down the evidence in rank order. At each RELEVANT chunk, note precision so far
    (relevant chunks seen / chunks seen). Score = sum of those notes / number of expected chunks.
    A chunk is relevant when its (source, section) is in the golden "expect" list.
    """
    # Challenge B: your code goes here
    raise NotImplementedError("B3c")


def score(item: dict, result: dict) -> dict:
    """B4. All the scores for one golden question and one pipeline result (from rag.pipeline.answer)."""
    # Challenge B: your code goes here
    raise NotImplementedError("B4")


def mean(values: list) -> float | None:
    """Given. The average of the values that are not None, to 2 places. None if there are none."""
    vals = [v for v in values if v is not None]
    return round(sum(vals) / len(vals), 2) if vals else None


def summarise(scores: list[dict]) -> dict:
    """Given. The eval report numbers for a list of scores (one per question)."""
    answers = [s for s in scores if s["kind"] == "answer"]
    others = [s for s in scores if s["kind"] != "answer"]
    return {
        "questions": len(scores),
        "faithfulness": mean([s["faithfulness"] for s in answers]),
        "relevance": mean([s["relevance"] for s in answers]),
        "precision": mean([s["precision"] for s in answers]),
        "hallucinated": [s["id"] for s in answers if s["faithfulness"] is not None and s["faithfulness"] < 1],
        "wrong_refusals": [s["id"] for s in answers if s["refused"]],
        "must_refuse": len(others),
        "refused_ok": sum(s["refusal_ok"] for s in others),
        "missed_refusals": [s["id"] for s in others if not s["refusal_ok"]],
    }
