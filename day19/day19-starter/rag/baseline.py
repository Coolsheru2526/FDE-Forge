"""Day 18, Challenge C: the baseline. How good is the naive pipeline, and which stage breaks?

Stage R6 Measure. Every golden question passes through four gates, in pipeline order:
    route -> search -> answer -> citation
A question that fails is blamed on the FIRST gate it fails. Day 19 must beat this score by 15%.
"""
from __future__ import annotations

import json
from pathlib import Path

EVAL = Path(__file__).parent.parent / "eval"
STAGES = ["route", "search", "answer", "citation"]


def load_golden() -> list[dict]:
    """Given. The 50 golden questions."""
    return json.loads((EVAL / "golden_set.json").read_text(encoding="utf-8"))["questions"]


# ---------- Challenge C ----------

def grade(item: dict, result: dict) -> dict:
    """C1. Grade one pipeline result against one golden question."""
    parsed = result["parsed"]
    found = {(e["source"], e["section"]) for e in result["evidence"]}
    expected = [(x["source"], x["section"]) for x in item["expect"]]
    by_cite = {e["cite"]: (e["source"], e["section"]) for e in result["evidence"]}

    route_ok = result["route"] == item["route"]
    search_ok = all(x in found for x in expected)
    if parsed is None:
        answer_ok = False
    elif item["kind"] == "answer":
        text = parsed.answer.lower()
        answer_ok = not parsed.refused and all(w.lower() in text for w in item["must_contain"])
    else:
        answer_ok = parsed.refused
    cited = {by_cite.get(c.strip()) for c in parsed.citations} if parsed else set()
    cite_ok = not result["problems"] and all(x in cited for x in expected)

    checks = {"route": route_ok, "search": search_ok, "answer": answer_ok, "citation": cite_ok}
    stage = next((s for s in STAGES if not checks[s]), "pass")
    return {"id": item["id"], "stage": stage, **checks}


def summarise(grades: list[dict]) -> dict:
    """C2. Count the grades by stage and give the baseline score."""
    out = {"questions": len(grades), "pass": 0, **{s: 0 for s in STAGES}}
    for g in grades:
        out[g["stage"]] += 1
    out["score"] = round(out["pass"] / len(grades), 2) if grades else 0.0
    return out
