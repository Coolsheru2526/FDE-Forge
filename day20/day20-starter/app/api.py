"""Day 10: the Rossmann store API (FastAPI).

Run from the repo folder:   python -m uvicorn app.api:app --reload
Then open http://127.0.0.1:8000/docs for the Swagger page.
Each endpoint only checks the request and calls a plain function in app/api_logic.py.
"""
from __future__ import annotations

from datetime import date, timedelta
from functools import lru_cache

import pandas as pd
from fastapi import Depends, FastAPI, HTTPException, Path, Query

from app.api_logic import FIRST_DAY, LAST_DAY, health, store_days, store_kpis
from app.api_schemas import AskIn, AskOut, AskTraceOut, HealthOut, PartsOut, StoreDaysOut, StoreKpisOut
from app.api_security import allowed_keys, rate_limit, require_api_key
from app.chat_logic import provider
from app.flow import ask_traced, parts_status
from app.rag_door import ask_rag
from src.dashboard_data import load_kept

app = FastAPI(
    title="Rossmann Store API",
    version="1.0.0",
    description="Store numbers and grounded answers for Rossmann store managers. "
                "Every endpoint except /health needs a key in the X-API-Key header.",
)


# ---- Dependencies (Challenge B) ----
@lru_cache(maxsize=1)
def get_sales() -> pd.DataFrame:
    """B3. Load the sales rows once for the whole server, not once per call."""
    return load_kept()


def get_provider() -> str:
    """Given. Which model /ask uses: CHAT_PROVIDER, else replay (no key needed)."""
    return provider()


PROTECTED = [Depends(require_api_key), Depends(rate_limit)]


# ---- A2 (Challenge A): GET /health ----
@app.get("/health", response_model=HealthOut, tags=["system"], summary="Is the API up?")
def get_health(df: pd.DataFrame = Depends(get_sales)) -> dict:
    """GET /health. Open to everyone, no key needed. Says the API is up and how much data it has loaded."""
    return health(df)


# ---- A3 (Challenge A): GET /store/{store_id}/kpis ----
@app.get("/store/{store_id}/kpis", response_model=StoreKpisOut, tags=["stores"],
         summary="Key numbers for one store", dependencies=PROTECTED)
def get_store_kpis(
    store_id: int = Path(ge=1, le=1115, description="Rossmann store id, 1 to 1115"),
    start: date = Query(date(2015, 1, 1), description="First day, YYYY-MM-DD"),
    end: date = Query(date(2015, 7, 31), description="Last day, YYYY-MM-DD"),
    df: pd.DataFrame = Depends(get_sales),
) -> dict:
    """GET /store/{store_id}/kpis. The four Day 9 numbers and the change vs last year for one store.

    Needs a valid key. 422 if the dates are in the wrong order or outside 2013-01-01 to 2015-07-31.
    404 if the store is not in the data.
    """
    # V2 (Challenge 2): dates must be in order and inside the data
    if end < start:
        raise HTTPException(status_code=422, detail="end must be on or after start")
    if start < FIRST_DAY or end > LAST_DAY:
        raise HTTPException(status_code=422, detail="dates must be between 2013-01-01 and 2015-07-31")
    result = store_kpis(df, store_id, start, end)
    if result is None:
        raise HTTPException(status_code=404, detail=f"Store {store_id} not found")
    return result


# ---- B3 (Challenge B): POST /ask ----
@app.post("/ask", response_model=AskOut, tags=["assistant"],
          summary="Ask the store assistant", dependencies=PROTECTED)
def post_ask(body: AskIn, provider_name: str = Depends(get_provider)) -> AskOut:
    """POST /ask. Answers one manager question from the store documents, with its sources.

    Needs a valid key. The body is checked by AskIn first (422 if it does not fit).
    Day 12: it goes through the same flow as /ask/trace (gate and source check), without the trace.
    """
    out = ask_traced(body.question, provider_name)
    return AskOut(answer=out["answer"], refused=out["refused"], sources=out["sources"])


# ---- Day 18 capstone: POST /v2/ask ----
@app.post("/v2/ask", response_model=AskOut, tags=["assistant"],
          summary="Ask the store assistant (Day 18 pipeline, with citations)", dependencies=PROTECTED)
def post_ask_v2(body: AskIn) -> AskOut:
    """POST /v2/ask. Searches the saved store, adds sales numbers when asked, and returns a checked,
    cited answer. An answer that fails the source check is not sent."""
    return ask_rag(body.question)


# ---- Day 11: written by the mobile team last night. No tests yet. ----
MAX_DAYS = 31


@app.get("/store/{store_id}/days", response_model=StoreDaysOut, tags=["stores"],
         summary="Day-by-day sales for one store", dependencies=PROTECTED)
def get_store_days(
    store_id: int = Path(ge=1, le=1115, description="Rossmann store id, 1 to 1115"),
    start: date = Query(description="First day, YYYY-MM-DD"),
    end: date = Query(description="Last day, YYYY-MM-DD"),
    promo: int | None = Query(None, ge=0, le=1, description="1 = promo days only, 0 = no-promo days only"),
    df: pd.DataFrame = Depends(get_sales),
) -> dict:
    """GET /store/{store_id}/days. One row per open day of one store, oldest first.

    Needs a valid key. promo=1 gives promo days only, promo=0 no-promo days only, no promo gives all.
    422 if the dates are in the wrong order, outside the data, or more than 31 days apart.
    404 if the store is not in the data. Closed days are not listed.
    """
    if end < start:
        raise HTTPException(status_code=422, detail="end must be on or after start")
    if start < FIRST_DAY or end > LAST_DAY:
        raise HTTPException(status_code=422, detail="dates must be between 2013-01-01 and 2015-07-31")
    if end - start >= timedelta(days=MAX_DAYS):
        raise HTTPException(status_code=422, detail=f"ask for at most {MAX_DAYS} days per call")
    result = store_days(df, store_id, start, end, promo)
    if result is None:
        raise HTTPException(status_code=404, detail=f"Store {store_id} not found")
    return result


# ---- Day 12, A3 (Challenge A): POST /ask/trace ----
@app.post("/ask/trace", response_model=AskTraceOut, tags=["assistant"],
          summary="Ask, and see what happened on the way", dependencies=PROTECTED)
def post_ask_trace(body: AskIn, provider_name: str = Depends(get_provider)) -> dict:
    """POST /ask/trace. The same answer as /ask, plus the search score, the 3 paragraphs and
    whether the model was called. Needs a valid key. For demos and for checking the flow."""
    return ask_traced(body.question, provider_name)


# ---- Day 12, B1 (Challenge B): GET /health/parts ----
@app.get("/health/parts", response_model=PartsOut, tags=["system"],
         summary="Is every part of the flow ready?", dependencies=PROTECTED)
def get_health_parts(df: pd.DataFrame = Depends(get_sales),
                     provider_name: str = Depends(get_provider)) -> dict:
    """GET /health/parts. One line each for data, search, prompt, model and keys.
    Needs a valid key, because it describes the set-up. Never shows a key, only how many."""
    return parts_status(df, allowed_keys(), provider_name)
