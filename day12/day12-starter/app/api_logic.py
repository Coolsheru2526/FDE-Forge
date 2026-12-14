"""Day 10: what each API endpoint does, as plain functions.

No FastAPI here, so the tests can check every value. app/api.py calls these.
Stages today: R1 Route -> R2 Key -> R3 Limit -> R4 Check input -> R5 Work -> R6 Reply
"""
from __future__ import annotations

from datetime import date

import pandas as pd

from app.answer import ask, load_test_set
from app.api_schemas import AskOut
from app.chat_logic import OFFLINE_NOTE, TEMPLATE
from app.retrieve import top_chunks
from app.schemas import REFUSAL
from src.dashboard_data import change_vs_last_year, filter_sales, kpi_tiles

FIRST_DAY, LAST_DAY = date(2013, 1, 1), date(2015, 7, 31)


def health(df: pd.DataFrame) -> dict:
    """Given. R5 Work for GET /health: is the data loaded?"""
    return {"status": "ok", "stores": int(df["Store"].nunique()), "rows": int(len(df))}


# ---------- Challenge A ----------

def store_kpis(df: pd.DataFrame, store_id: int, start: date, end: date) -> dict | None:
    """A1. R5 Work for GET /store/{store_id}/kpis.

    - If store_id is not in df["Store"], return None (the endpoint turns that into 404).
    - rows = filter_sales(df, store_id, start, end)   (Day 9 B1)
    - If rows is empty, return the dict below with all four numbers 0 and change_vs_last_year None.
    - tiles = kpi_tiles(rows)                          (Day 9 A1)
    - change = change_vs_last_year(all rows of this store in df, end as text "YYYY-MM")  (Day 9 A2)
    Return a dict with exactly these keys, in this order:
      "store", "start", "end"  (start and end as text "YYYY-MM-DD"),
      "sales_per_day", "customers_per_day", "sales_per_customer", "store_days",
      "change_vs_last_year"
    """
    if store_id not in set(df["Store"]):
        return None
    rows = filter_sales(df, store_id, start, end)
    out = {"store": store_id, "start": start.isoformat(), "end": end.isoformat()}
    if rows.empty:
        return {**out, "sales_per_day": 0, "customers_per_day": 0, "sales_per_customer": 0.0,
                "store_days": 0, "change_vs_last_year": None}
    tiles = kpi_tiles(rows)
    change = change_vs_last_year(df[df["Store"] == store_id], end.strftime("%Y-%m"))
    return {**out,
            "sales_per_day": tiles["Sales per day"],
            "customers_per_day": tiles["Customers per day"],
            "sales_per_customer": tiles["Sales per customer"],
            "store_days": tiles["Store-days"],
            "change_vs_last_year": change}


# ---------- Challenge B ----------

def ask_api(question: str, provider_name: str = "replay") -> AskOut:
    """B2. R5 Work for POST /ask. The question is already checked by AskIn.

    1. If the question is one of the 33 saved questions (same text), use that item.
       Otherwise, if provider_name is "replay", return answer=OFFLINE_NOTE, refused=True, sources=[].
       Otherwise build {"id": "live", "question": question, "chunks": top_chunks(question)}.
    2. Call ask(TEMPLATE, item, provider_name). It returns (prompt, raw, parsed).
    3. parsed is None (contract broken): answer "Sorry, I could not read the answer. Please ask again.",
       refused=True, sources=[].
       parsed.refused: answer=REFUSAL, refused=True, sources=[].
       Otherwise: answer=parsed.answer, refused=False, sources=parsed.citations.
    Return an AskOut.
    """
    known = {i["question"]: i for i in load_test_set()}
    if question in known:
        item = known[question]
    elif provider_name == "replay":
        return AskOut(answer=OFFLINE_NOTE, refused=True, sources=[])
    else:
        item = {"id": "live", "question": question, "chunks": top_chunks(question)}
    _, _, parsed = ask(TEMPLATE, item, provider_name)
    if parsed is None:
        return AskOut(answer="Sorry, I could not read the answer. Please ask again.", refused=True, sources=[])
    if parsed.refused:
        return AskOut(answer=REFUSAL, refused=True, sources=[])
    return AskOut(answer=parsed.answer, refused=False, sources=parsed.citations)


# ---------- Day 11: written by the mobile team last night. No tests yet. ----------

def store_days(df: pd.DataFrame, store_id: int, start: date, end: date, promo: int | None = None) -> dict | None:
    """R5 Work for GET /store/{store_id}/days: the open days of one store between two dates.

    Returns None if the store is not in df (the endpoint turns that into 404).
    Keeps rows with start <= Date <= end (both days included). promo 0 or 1 keeps only those days.
    Returns {"store", "start", "end", "promo", "count", "days"}; each day has date, sales, customers, promo.
    """
    if store_id not in set(df["Store"]):
        return None
    rows = df[(df["Store"] == store_id)
              & (df["Date"] >= pd.Timestamp(start)) & (df["Date"] <= pd.Timestamp(end))]
    if promo is not None:
        rows = rows[rows["Promo"] == promo]
    days = [
        {"date": d.strftime("%Y-%m-%d"), "sales": int(s), "customers": int(c), "promo": int(p)}
        for d, s, c, p in zip(rows["Date"], rows["Sales"], rows["Customers"], rows["Promo"])
    ]
    days.sort(key=lambda day: day["date"])
    return {"store": store_id, "start": start.isoformat(), "end": end.isoformat(),
            "promo": promo, "count": len(days), "days": days}
