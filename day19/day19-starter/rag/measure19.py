"""Day 19. Given: do not edit. Search accuracy: is the right section ranked FIRST?

Day 18 graded whole answers. That number also moves with the model, so it hides search fixes.
Day 19 measures search on its own, on the 38 golden questions that need a document section:
    top-1  share of questions where the expected document section(s) come first
           (for a question that needs two sections, both must be in the first two places)
The sales fact is not counted: it always comes from the sales table, not from search.
"""
from __future__ import annotations

from rag.baseline import load_golden


def doc_sections(item: dict) -> list[tuple[str, str]]:
    return [(x["source"], x["section"]) for x in item["expect"] if x["source"] != "train_eda.csv"]


def doc_questions() -> list[dict]:
    return [g for g in load_golden() if doc_sections(g)]


def first_place(item: dict, results: list[dict]) -> bool:
    """True when every expected section is within the first len(expected) results."""
    want = doc_sections(item)
    got = [(c["source"], c["section"]) for c in results[: len(want)]]
    return all(w in got for w in want)


def top1(search, items: list[dict] | None = None) -> dict:
    """search(question) -> best-first chunks. Returns {"right": n, "of": n, "score": share, "missed": [ids]}."""
    items = items if items is not None else doc_questions()
    missed = [g["id"] for g in items if not first_place(g, search(g["question"]))]
    right = len(items) - len(missed)
    return {"right": right, "of": len(items), "score": round(right / len(items), 2) if items else 0.0, "missed": missed}
