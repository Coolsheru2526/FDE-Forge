"""Day 12: one door for every question, and one place to see if every part is up.

Stages today: I1 Question -> I2 Search -> I3 Gate -> I4 Prompt + model -> I5 Source check -> I6 Screen
The API (app/api.py) calls these functions. The screens call the API. Nothing else.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from app.answer import load_test_set
from app.api_client import ApiError, StoreApi
from app.api_logic import ask_api
from app.api_schemas import AskOut
from app.chat_logic import OFFLINE_NOTE, TEMPLATE
from app.retrieve import load_chunks, top_chunks
from app.schemas import REFUSAL
from app.settings import get_api_key

ROOT = Path(__file__).parent.parent
MIN_SCORE = json.loads((ROOT / "config" / "flow.json").read_text(encoding="utf-8"))["min_score"]
START_API = "python -m uvicorn app.api:app"


# ---------- Challenge A ----------

def must_have_source(out: AskOut) -> AskOut:
    """A1. I5 Source check: an answer with no source is not allowed to leave the API.

    - out.refused is False and out.sources is empty:
      return AskOut(answer=REFUSAL, refused=True, sources=[]).
    - Anything else: return out unchanged.
    """
    if not out.refused and not out.sources:
        return AskOut(answer=REFUSAL, refused=True, sources=[])
    return out


def ask_traced(question: str, provider_name: str = "replay", min_score: float = MIN_SCORE) -> dict:
    """A2. I2 to I5 for one question. Return the answer and what happened on the way.

    1. I2 Search. If the question is one of the 33 saved questions (same text), use that item's
       "chunks". Otherwise chunks = top_chunks(question).
    2. top_score = chunks[0]["score"] rounded to 3 places. paragraphs = the "label" of each chunk.
    3. I3 Gate. If top_score < min_score: answer REFUSAL, refused True, sources [],
       model_called False. Do not call ask_api.
    4. Otherwise: out = must_have_source(ask_api(question, provider_name)).
       model_called is True, except when out.answer is OFFLINE_NOTE (replay has no saved reply).
    Return a dict with exactly these keys, in this order:
      "answer", "refused", "sources", "top_score", "paragraphs", "model_called"
    """
    saved = {i["question"]: i for i in load_test_set()}
    chunks = saved[question]["chunks"] if question in saved else top_chunks(question)
    top_score = round(chunks[0]["score"], 3)
    paragraphs = [c["label"] for c in chunks]
    if top_score < min_score:
        out, called = AskOut(answer=REFUSAL, refused=True, sources=[]), False
    else:
        out = must_have_source(ask_api(question, provider_name))
        called = out.answer != OFFLINE_NOTE
    return {"answer": out.answer, "refused": out.refused, "sources": out.sources,
            "top_score": top_score, "paragraphs": paragraphs, "model_called": called}


# ---------- Challenge B ----------

def parts_status(df: pd.DataFrame, keys: list[str], provider_name: str = "replay") -> dict:
    """B1. Is every part of the flow ready? One line per part. Never show a key.

    Each part is {"ok": True or False, "detail": text}:
      "data":   ok if df has rows.         detail "62 stores, 48,115 rows" (with commas), or "no rows"
      "search": ok if load_chunks() gives at least 1 paragraph.  detail "40 paragraphs"
      "prompt": ok if TEMPLATE exists and its text holds both {question} and {chunks}.
                detail "grounded_answer.md", or "grounded_answer.md missing or broken"
      "model":  provider_name "replay": ok, detail "replay: 33 saved questions" (count of load_test_set()).
                Any other provider: ok if get_api_key(provider_name) works, detail "<provider>: key set";
                if it raises, not ok, detail "<provider>: key missing".
      "keys":   ok if keys is not empty. detail "1 key set", "2 keys set" (the count only), or "no keys set"
    Return {"status": "ok" if every part is ok else "degraded",
            "parts": {"data": ..., "search": ..., "prompt": ..., "model": ..., "keys": ...}}
    """
    rows = len(df)
    data = {"ok": rows > 0,
            "detail": f"{df['Store'].nunique():,} stores, {rows:,} rows" if rows else "no rows"}
    n = len(load_chunks())
    search = {"ok": n > 0, "detail": f"{n} paragraphs"}
    text = TEMPLATE.read_text(encoding="utf-8") if TEMPLATE.exists() else ""
    good = "{question}" in text and "{chunks}" in text
    prompt = {"ok": good, "detail": TEMPLATE.name if good else f"{TEMPLATE.name} missing or broken"}
    if provider_name == "replay":
        model = {"ok": True, "detail": f"replay: {len(load_test_set())} saved questions"}
    else:
        try:
            get_api_key(provider_name)
            model = {"ok": True, "detail": f"{provider_name}: key set"}
        except (ValueError, RuntimeError):
            model = {"ok": False, "detail": f"{provider_name}: key missing"}
    n_keys = len(keys)
    key_part = {"ok": n_keys > 0,
                "detail": "no keys set" if not n_keys else f"{n_keys} key{'s' if n_keys > 1 else ''} set"}
    parts = {"data": data, "search": search, "prompt": prompt, "model": model, "keys": key_part}
    return {"status": "ok" if all(p["ok"] for p in parts.values()) else "degraded", "parts": parts}


def api_status_line(api: StoreApi) -> str:
    """B2. The one line the dashboard shows in its sidebar about the API.

    - api.health() works: "API: up (62 stores, 48,115 rows)"   (numbers from the reply, with commas)
    - ApiError with status 0: "API: not running. Start it with: " + START_API
    - Any other ApiError:     "API: error " + the status, for example "API: error 500"
    """
    try:
        h = api.health()
    except ApiError as err:
        if err.status == 0:
            return "API: not running. Start it with: " + START_API
        return f"API: error {err.status}"
    return f"API: up ({h['stores']:,} stores, {h['rows']:,} rows)"
