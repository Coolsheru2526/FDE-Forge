"""Day 18 capstone: the assistant's new door. POST /v2/ask answers through the Day 18 pipeline.

The old POST /ask (Day 10-12) stays as it is, so nothing that uses it breaks.
"""
from __future__ import annotations

import hashlib
import json
import os
import time
from functools import lru_cache
from pathlib import Path

from app.api_schemas import AskOut
from rag.evals import answer_relevance, faithfulness
from rag.pipeline import TEMPLATE, answer
from rag.trace import prompt_version
from rag.store import load_store
from src.dashboard_data import load_kept

UNVERIFIED = "I found an answer but could not check it against the sources, so I will not give it."
RAG_K = 4   # 3 misses the regional office email for K4; 5 lets K6 answer from a wrong row (refer ANSWER-KEY.md)
UNREADABLE = "Sorry, I could not read the answer. Please ask again."


def is_question_email(chunk: dict) -> bool:
    """A store manager's email asks a question. It is not a rule, so it must never be used as evidence."""
    return chunk["doc_type"] == "email" and "(from Store manager" in chunk["section"]


def without_questions(store: dict) -> dict:
    """The store minus the store managers' question emails (rows and chunks kept in step)."""
    keep = [i for i, c in enumerate(store["chunks"]) if not is_question_email(c)]
    return {"vectors": store["vectors"][keep], "chunks": [store["chunks"][i] for i in keep]}


@lru_cache(maxsize=1)
def store_and_sales() -> tuple[dict, object]:
    """Load the saved store and the sales rows once per server."""
    return without_questions(load_store()), load_kept()


def rag_provider() -> str:
    """Which model /v2/ask uses: RAG_PROVIDER, else the stand-in (no key needed)."""
    return os.environ.get("RAG_PROVIDER", "standin")


def trace_file() -> Path:
    """Given. Where live traces go: TRACE_FILE, else traces/live.jsonl."""
    return Path(os.environ.get("TRACE_FILE", "traces/live.jsonl"))


# ---------- Day 20 capstone ----------

def trace_live(question: str, result: dict, shown: AskOut, provider: str, ms: float) -> dict:
    """Capstone. Score one live answer (no golden set needed), add its trace to trace_file(), return the trace."""
    # Capstone: your code goes here
    raise NotImplementedError("Capstone")


def ask_rag(question: str, provider: str | None = None) -> AskOut:
    store, df = store_and_sales()
    provider = provider or rag_provider()
    start = time.perf_counter()
    r = answer(question, store, df, provider=provider, k=RAG_K)
    ms = (time.perf_counter() - start) * 1000
    parsed = r["parsed"]
    if parsed is None:
        out = AskOut(answer=UNREADABLE, refused=True, sources=[])
    elif parsed.refused:
        out = AskOut(answer=parsed.answer, refused=True, sources=[])
    elif r["problems"]:
        out = AskOut(answer=UNVERIFIED, refused=True, sources=[])
    else:
        out = AskOut(answer=parsed.answer, refused=False, sources=parsed.citations)
    try:
        trace_live(question, r, out, provider, ms)
    except NotImplementedError:
        pass   # Day 20 capstone not done yet: the answer still goes out, untraced
    return out
