"""Day 17. Given: do not edit. How well a set of chunks lets search find the right place.

Search is the Day 5 toy search (word-count embedder from app/retrieve.py), so everyone gets
the same numbers. Day 18 swaps in the real retriever.
"""
from __future__ import annotations

import json
from pathlib import Path

from app.retrieve import embed

EVAL = Path(__file__).parent.parent / "eval"


def load_questions() -> list[dict]:
    return json.loads((EVAL / "day17_questions.json").read_text(encoding="utf-8"))["questions"]


def load_key_rules() -> list[str]:
    return json.loads((EVAL / "day17_key_rules.json").read_text(encoding="utf-8"))["rules"]


def search(chunks: list[dict], question: str, k: int = 3) -> list[dict]:
    """The k chunks closest to the question, best first. Each search text is "cite: text"."""
    scores = embed([f"{c['cite']}: {c['text']}" for c in chunks]) @ embed([question])[0]
    order = sorted(range(len(chunks)), key=lambda i: -scores[i])[:k]
    return [{**chunks[i], "score": round(float(scores[i]), 3)} for i in order]


def hit_at_k(chunks: list[dict], questions: list[dict], k: int = 3) -> tuple[int, list[str]]:
    """How many questions have a chunk from the right source AND section in the top k. Also the missed ids."""
    hits, missed = 0, []
    for q in questions:
        top = search(chunks, q["question"], k)
        if any(c["source"] == q["source"] and c["section"] == q["section"] for c in top):
            hits += 1
        else:
            missed.append(q["id"])
    return hits, missed


def broken_sentences(chunks: list[dict]) -> int:
    """Chunks that start or end in the middle of a sentence.

    A chunk is whole when its text starts with a capital letter or a digit and ends with . ! or ?
    """
    def whole(text: str) -> bool:
        return bool(text) and (text[0].isupper() or text[0].isdigit()) and text.rstrip()[-1] in ".!?"
    return sum(1 for c in chunks if not whole(c["text"]))


def wrong_citations(chunks: list[dict], docs: list[dict]) -> int:
    """Chunks whose text is not inside the document their citation points to (same source + section + page + row)."""
    home = {}
    for d in docs:
        key = (d["source"], d["section"], d["page"], d["row"])
        home[key] = home.get(key, "") + " " + d["text"]
    return sum(1 for c in chunks if c["text"] not in home.get((c["source"], c["section"], c["page"], c["row"]), ""))
