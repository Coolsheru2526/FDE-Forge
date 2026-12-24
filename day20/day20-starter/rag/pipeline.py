"""Day 18, Challenge B: one live pipeline, from a question to a checked, cited answer.

Stages: R1 Store -> R2 Evidence -> R3 Prompt -> R4 Model -> R5 Check
Nothing is saved in advance. Every answer is searched, written and checked while you wait.
"""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

from app.answer_lab import parse_reply
from app.schemas import GroundedAnswer
from rag.sales_facts import is_number_question, parse_store_month, sales_fact
from rag.store import retrieve

ROOT = Path(__file__).parent.parent
TEMPLATE = ROOT / "prompts" / "rag_answer.md"
CLARIFY = "Which store and month do you mean? For example: 'store 262 in July 2015'."
LABEL = re.compile(r"\[([^\[\]]+)\]")
NUMBER = re.compile(r"\d+(?:[.:,]\d+)*")


def numbers(text: str) -> set[str]:
    """Given. Every number in a text, with [labels] taken out first. '22:00', '4.2' and '21,730' stay whole."""
    return {n.rstrip(".,:") for n in NUMBER.findall(LABEL.sub(" ", text))}


def call_model(prompt: str, provider: str) -> str:
    """Given. "standin" (no key, the default), "noisy" or "noisy:<run>" (Day 20, no key),
    "gemini" or "anthropic" (need a key in .env)."""
    if provider == "noisy" or provider.startswith("noisy:"):
        from rag.noisy import generate as noisy
        return noisy(prompt, int(provider.split(":")[1]) if ":" in provider else 1)
    if provider == "standin":
        from rag.standin import generate
        return generate(prompt)
    from app.llm import call_model as live
    return live(prompt, provider)


# ---------- Challenge B ----------

def gather_evidence(question: str, store: dict, df: pd.DataFrame, k: int = 3) -> dict:
    """B1. R2 Evidence: decide what the answer may use."""
    if is_number_question(question):
        parsed = parse_store_month(question)
        if parsed is None:
            return {"route": "clarify", "evidence": [], "note": CLARIFY}
        store_id, month = parsed
        fact = sales_fact(df, store_id, month)
        if fact is None:
            return {"route": "no data", "evidence": [],
                    "note": f"There are no sales rows for store {store_id} in {month}, so I cannot give a number."}
        return {"route": "sales + documents", "evidence": [fact] + retrieve(store, question, k), "note": None}
    return {"route": "documents", "evidence": retrieve(store, question, k), "note": None}


def build_prompt(template: str, question: str, evidence: list[dict]) -> str:
    """B2. R3 Prompt: put the evidence and the question into the template."""
    lines = "\n".join(f"[{e['cite']}] {e['text']}" for e in evidence)
    return template.replace("{evidence}", lines).replace("{question}", question)


def check_answer(parsed: GroundedAnswer | None, evidence: list[dict]) -> list[str]:
    """B3. R5 Check: everything wrong with one answer. [] means nothing found."""
    if parsed is None:
        return ["format: the reply is not a valid answer"]
    if parsed.refused:
        return []
    given = {e["cite"]: e for e in evidence}
    cited = list(dict.fromkeys([c.strip() for c in parsed.citations] + [m.strip() for m in LABEL.findall(parsed.answer)]))
    problems = [f"unknown source: {c}" for c in cited if c not in given]
    if not cited:
        problems.append("no citation")
    allowed: set[str] = set()
    for c in cited:
        if c in given:
            allowed |= numbers(given[c]["text"]) | numbers(c)
    problems += [f"unsupported number: {n}" for n in sorted(numbers(parsed.answer) - allowed)]
    return problems


def answer(question: str, store: dict, df: pd.DataFrame, template: str | None = None,
           provider: str = "standin", k: int = 3) -> dict:
    """B4. The whole pipeline for one question."""
    template = template if template is not None else TEMPLATE.read_text(encoding="utf-8")
    found = gather_evidence(question, store, df, k)
    if found["note"] is not None:
        parsed = GroundedAnswer(answer=found["note"], citations=[], refused=True)
        prompt, raw = "", found["note"]
    else:
        prompt = build_prompt(template, question, found["evidence"])
        raw = call_model(prompt, provider)
        parsed = parse_reply(raw)
    return {"question": question, "route": found["route"], "evidence": found["evidence"], "prompt": prompt,
            "raw": raw, "parsed": parsed, "problems": check_answer(parsed, found["evidence"])}
