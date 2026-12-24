"""Day 20, Challenge A: the golden set. Write the eval BEFORE you change the assistant.

Stage E1 Golden set. A golden question says what a good answer must look like:
  kind "answer"   the assistant must answer, find the "expect" chunks, and use the "must_contain" words
  kind "refuse"   the assistant must refuse (the documents and sales data cannot answer it)
  kind "clarify"  the assistant must ask which store and month
"""
from __future__ import annotations

import json
from pathlib import Path

EVAL = Path(__file__).parent.parent / "eval"
SETS = ("golden_set", "negative_set", "edge_cases")
KINDS = {"answer", "refuse", "clarify"}


def read_set(name: str) -> list[dict]:
    """Given. The questions in eval/<name>.json, or [] if the file does not exist yet."""
    path = EVAL / f"{name}.json"
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))["questions"]


# ---------- Challenge A ----------

def problems(item: dict, seen_ids: set[str]) -> list[str]:
    """A1. Everything wrong with one eval question. [] means it can be used.

    Rules: a new, non-empty "id"; a "question" that is text (it may be empty, for edge cases);
    "kind" is answer, refuse or clarify; an "answer" needs a non-empty "expect" list and a
    non-empty "must_contain" list; a "refuse" or "clarify" question must not expect any chunks.
    """
    # Challenge A: your code goes here
    raise NotImplementedError("A1")


def load_eval(names: tuple[str, ...] = SETS) -> tuple[list[dict], list[str]]:
    """Given. (usable questions from every set, problems found). Each question gets "set": its file name."""
    seen: set[str] = set()
    items, found = [], []
    for name in names:
        for item in read_set(name):
            bad = problems(item, seen)
            if bad:
                found += [f"{name} {item.get('id', '?')}: {b}" for b in bad]
                continue
            seen.add(item["id"])
            items.append({**item, "set": name})
    return items, found
