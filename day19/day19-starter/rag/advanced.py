"""Day 19: Advanced RAG. Better search for the Day 18 pipeline, and memory for follow-up questions.

Stages, in the order a question travels:
    F Follow-up -> W Rewrite -> M MultiQuery + merge -> H Hybrid -> K Re-rank -> P Parent -> answer (Day 18)

Day 18 searched once, with the manager's own words, and kept the top 3. Today every stage below
gives search a better chance. The answer, check and grading code from Day 18 is reused unchanged.
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

import pandas as pd

from app.answer_lab import parse_reply
from app.retrieve import STOPWORDS, _stem
from app.schemas import GroundedAnswer
from rag.pipeline import CLARIFY, TEMPLATE, build_prompt, call_model, check_answer
from rag.sales_facts import is_number_question, parse_store_month, sales_fact
from rag.store import retrieve

ROOT = Path(__file__).parent.parent
REWRITE = ROOT / "prompts" / "rewrite.md"
FOLLOWUP = ROOT / "prompts" / "followup.md"
WORD_LIST = ROOT / "data" / "manager_words.csv"


def words(text: str) -> set[str]:
    """Given. The meaning words of a text: lower case, small words like "the" dropped, endings cut."""
    return {_stem(w) for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOPWORDS}


def glossary_lines() -> str:
    """Given. data/manager_words.csv as prompt lines: "- cut our prices = start a price war"."""
    with WORD_LIST.open(encoding="utf-8") as f:
        return "\n".join(f"- {r['manager_words']} = {r['document_words']}" for r in csv.DictReader(f))


def call_rewriter(prompt: str, provider: str = "standin") -> str:
    """Given. "standin" uses rag/standin_rewrite.py (no key). Other providers need a key in .env."""
    if provider == "standin":
        from rag.standin_rewrite import generate
        return generate(prompt)
    return call_model(prompt, provider)


# ---------- Challenge A: rewrite + MultiQuery ----------

def rewrite(question: str, n: int = 3, template: str | None = None, provider: str = "standin") -> list[str]:
    """A1. W Rewrite: ask the model for n versions of the question in the documents' words.

    - template: the text of prompts/rewrite.md (read it if template is None).
    - Fill "{glossary}" with glossary_lines() and "{question}" with the question.
    - Send the prompt with call_rewriter(prompt, provider).
    - The reply has one version per line. Clean each line: strip spaces and any "1." "2)" "-" "*" in front.
    - Drop empty lines, repeats, and any line that is the question itself (any case).
    - Return at most n versions, in the order the model wrote them.
    The stand-in model only follows rules your prompt states (refer the top of rag/standin_rewrite.py).
    """
    raise NotImplementedError("A1: rewrite")


def fuse(lists: list[list[dict]], c: int = 60) -> list[dict]:
    """A2. M Merge: reciprocal rank fusion of several best-first result lists.

    - A chunk at rank r (1 = first) in one list earns 1 / (c + r) points. Add its points over all lists.
    - Chunks are the same chunk when their "id" is the same. Keep the first copy you saw.
    - Return one list, best first, with no repeats. Each chunk is a copy with "fused" = its points, rounded to 4 places.
    - Ties keep the order in which the chunks were first seen. No lists, or only empty lists: [].
    """
    raise NotImplementedError("A2: fuse")


def multi_query(question: str, store: dict, depth: int = 10, n: int = 3,
                template: str | None = None, provider: str = "standin") -> dict:
    """A3. M MultiQuery: search with the question and each version, then merge.

    - versions = the question itself first, then rewrite(question, n, template, provider).
    - Search each version with retrieve(store, version, depth).
    - Merge all the result lists with fuse().
    - Return {"versions": versions, "pool": the merged list}.
    """
    raise NotImplementedError("A3: multi_query")


# ---------- Challenge B: hybrid + re-rank ----------

def keyword_score(question: str, chunk: dict) -> float:
    """B1. H Keyword side: share of the question's words found in the chunk's section and text.

    - Use words() for both sides. The chunk side is its "section" and "text" together.
    - Score = (question words found in the chunk) / (question words), rounded to 3 places.
    - A question with no words scores 0.0.
    """
    raise NotImplementedError("B1: keyword_score")


def hybrid(store: dict, question: str, k: int = 3, w: float = 0.5) -> list[dict]:
    """B2. H Hybrid: mix the keyword score with the meaning score from retrieve().

    - Score every chunk in the store with retrieve() (its "score" is the meaning score).
    - hybrid = w * keyword_score + (1 - w) * meaning score, rounded to 3 places. Store it as "hybrid".
    - Return the k chunks with the highest "hybrid", best first.
    """
    raise NotImplementedError("B2: hybrid")


def rerank(versions: list[str], candidates: list[dict], keep: int = 3) -> list[dict]:
    """B3. K Re-rank: score every candidate again by the words it shares with ANY version.

    - wanted = all the words() of all the versions together.
    - "rerank" = how many of the wanted words appear in the candidate's section and text (use words()).
    - Sort by "rerank", highest first. On a tie, keep the candidate's earlier position in candidates.
    - Return the first keep candidates, each a copy with "rerank" added.
    """
    raise NotImplementedError("B3: rerank")


# ---------- Challenge C: parent-child + the full search ----------

def parent_id(chunk: dict) -> str:
    """Given. The section a chunk belongs to: "sop_store_operations_v4.2.txt > 2. Opening hours"."""
    return f"{chunk['source']} > {chunk['section']}"


def expand_parents(children: list[dict], all_chunks: list[dict], max_parents: int = 2) -> list[dict]:
    """C1. P Parent: swap the winning children for their whole sections.

    - Walk children best first. A child's parent is parent_id(child). Skip a parent you already have.
    - The family = every chunk in all_chunks with that parent_id, in all_chunks order.
    - A family of one: keep that chunk as it is (a copy).
    - A bigger family: one chunk made from the best child, with
        "text" = the family's texts joined by one space, "id" = the parent_id,
        "page" = the lowest page, "children" = the family size,
        "cite" = "<source> p.<lowest>-<highest> > <section> (version <version>)"
        (one page only: " p.<page>"; no pages: nothing; no version: no " (version ...)").
    - Stop when you have max_parents parents. Return them in order.
    """
    raise NotImplementedError("C1: expand_parents")


def search_v2(question: str, store: dict, k: int = 3, depth: int = 10, parents: int = 0,
              template: str | None = None, provider: str = "standin") -> list[dict]:
    """C2. The Day 19 search: MultiQuery, then re-rank, then (if parents > 0) parent sections.

    - found = multi_query(question, store, depth, 3, template, provider).
    - Re-rank found["pool"] with found["versions"], keeping max(k, parents) candidates.
    - parents > 0: return expand_parents(those, store["chunks"], parents).
    - Otherwise: return the first k.
    """
    raise NotImplementedError("C2: search_v2")


# ---------- Challenge D: follow-up questions ----------

def standalone(message: str, history: list[str], template: str | None = None, provider: str = "standin") -> str:
    """D1. F Follow-up: turn the newest message into a question that makes sense on its own.

    - No history: return the message unchanged, and do not call the model.
    - template: the text of prompts/followup.md (read it if template is None).
    - "{chat}" = the last 3 questions of history, one per line, each written as "User: <question>".
    - "{question}" = the message.
    - Send it with call_rewriter(prompt, provider). Return the first non-empty line of the reply, stripped.
      An empty reply: return the message.
    """
    raise NotImplementedError("D1: standalone")


# ---------- Given: the Day 18 pipeline with the Day 19 search plugged in ----------

def gather_v2(question: str, store: dict, df: pd.DataFrame, k: int = 3, **search) -> dict:
    """Given. Day 18 gather_evidence, but documents come from search_v2."""
    docs = lambda: search_v2(question, store, k, **search)  # noqa: E731
    if is_number_question(question):
        parsed = parse_store_month(question)
        if parsed is None:
            return {"route": "clarify", "evidence": [], "note": CLARIFY}
        fact = sales_fact(df, *parsed)
        if fact is None:
            return {"route": "no data", "evidence": [],
                    "note": f"There are no sales rows for store {parsed[0]} in {parsed[1]}, so I cannot give a number."}
        return {"route": "sales + documents", "evidence": [fact] + docs(), "note": None}
    return {"route": "documents", "evidence": docs(), "note": None}


def answer_v2(question: str, store: dict, df: pd.DataFrame, history: list[str] | None = None,
              template: str | None = None, provider: str = "standin", k: int = 3, **search) -> dict:
    """Given. One chat turn: follow-up -> Day 19 search -> Day 18 prompt, model and check."""
    asked = standalone(question, history or [], provider=provider)
    template = template if template is not None else TEMPLATE.read_text(encoding="utf-8")
    found = gather_v2(asked, store, df, k, provider=provider, **search)
    if found["note"] is not None:
        parsed, prompt, raw = GroundedAnswer(answer=found["note"], citations=[], refused=True), "", found["note"]
    else:
        prompt = build_prompt(template, asked, found["evidence"])
        raw = call_model(prompt, provider)
        parsed = parse_reply(raw)
    return {"question": question, "asked": asked, "route": found["route"], "evidence": found["evidence"],
            "prompt": prompt, "raw": raw, "parsed": parsed, "problems": check_answer(parsed, found["evidence"])}
