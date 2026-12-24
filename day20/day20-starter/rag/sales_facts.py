"""Day 17, Challenge D: answers that need numbers come from the sales table, not the documents.

No document says how store 262 sold in July 2015. The sales table does. Today we turn one
store-month of the sales table into a "fact chunk" that can be cited like any document chunk.
Numbers follow kpi_definitions.md: open days with sales above zero only (load_kept() already does that).
"""
from __future__ import annotations

import re

import pandas as pd

MONTHS = {"january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6, "july": 7,
          "august": 8, "september": 9, "october": 10, "november": 11, "december": 12}
NUMBER_WORDS = ["sales", "sold", "revenue", "turnover", "customers", "how much", "average", "per day", "uplift"]
STORE = re.compile(r"\bstore\s+(\d+)\b", re.IGNORECASE)


# ---------- Challenge D ----------

def is_number_question(question: str) -> bool:
    """D1. True when the question names a store ("store 262", any case) AND contains one of NUMBER_WORDS
    (any case). Otherwise False. Example: "How did store 262 sell in July 2015?" -> False ("sell" is not listed);
    "What were store 262 sales in July 2015?" -> True.
    """
    text = question.lower()
    return bool(STORE.search(question)) and any(word in text for word in NUMBER_WORDS)


def parse_store_month(question: str) -> tuple[int, str] | None:
    """D2. The store number and month asked about, as (262, "2015-07").

    - Store: the number after the word "store" (any case).
    - Month: a full month name from MONTHS (any case) followed by a 4-digit year, for example "July 2015".
    - Return None if either is missing.
    """
    store = STORE.search(question)
    month = re.search(r"\b(" + "|".join(MONTHS) + r")\s+(\d{4})\b", question, re.IGNORECASE)
    if not store or not month:
        return None
    return int(store.group(1)), f"{month.group(2)}-{MONTHS[month.group(1).lower()]:02d}"


def sales_fact(df: pd.DataFrame, store: int, month: str) -> dict | None:
    """D3. One store-month of the sales table as a citable fact chunk. df is load_kept().

    - rows = the rows of df for this store whose Date falls in month ("2015-07"). No rows: return None.
    - promo = rows with Promo 1, plain = rows with Promo 0.
    - sales_per_day = round(mean Sales of rows); customers_per_day = round(mean Customers of rows);
      promo_per_day / plain_per_day = round(mean Sales) of promo / plain (None if that group is empty);
      uplift = round((promo mean / plain mean - 1) * 100, 1) from the UNrounded means (None if a group is empty).
    - text = "Store 262, 2015-07: 31 open days. Sales per day 20814 euros. Customers per day 2970.
              Promo days 11, sales per day 23456. Non-promo days 20, sales per day 19500. Promo day uplift 20.3%."
      (one line; a part whose number is None says "n/a" instead of the number; no "%" after n/a)
    Return a dict with these keys:
      "text", "source": "train_eda.csv", "doc_type": "sales", "section": "Store 262, 2015-07",
      "page": None, "row": None, "version": None,
      "id": "train_eda.csv#262-2015-07", "cite": "sales table train_eda.csv > Store 262, 2015-07 (31 store-days)",
      "numbers": {"open_days", "sales_per_day", "customers_per_day", "promo_days", "promo_per_day",
                  "plain_days", "plain_per_day", "uplift"}
    """
    rows = df[(df["Store"] == store) & (df["Date"].dt.strftime("%Y-%m") == month)]
    if rows.empty:
        return None
    promo, plain = rows[rows["Promo"] == 1], rows[rows["Promo"] == 0]
    promo_mean = promo["Sales"].mean() if len(promo) else None
    plain_mean = plain["Sales"].mean() if len(plain) else None
    n = {
        "open_days": int(len(rows)),
        "sales_per_day": int(round(rows["Sales"].mean())),
        "customers_per_day": int(round(rows["Customers"].mean())),
        "promo_days": int(len(promo)),
        "promo_per_day": None if promo_mean is None else int(round(promo_mean)),
        "plain_days": int(len(plain)),
        "plain_per_day": None if plain_mean is None else int(round(plain_mean)),
        "uplift": None if promo_mean is None or plain_mean is None
        else round((promo_mean / plain_mean - 1) * 100, 1),
    }

    def show(value, unit=""):
        return "n/a" if value is None else f"{value}{unit}"

    text = (f"Store {store}, {month}: {n['open_days']} open days. Sales per day {n['sales_per_day']} euros. "
            f"Customers per day {n['customers_per_day']}. Promo days {n['promo_days']}, sales per day "
            f"{show(n['promo_per_day'])}. Non-promo days {n['plain_days']}, sales per day {show(n['plain_per_day'])}. "
            f"Promo day uplift {show(n['uplift'], '%')}.")
    section = f"Store {store}, {month}"
    return {"text": text, "source": "train_eda.csv", "doc_type": "sales", "section": section,
            "page": None, "row": None, "version": None, "id": f"train_eda.csv#{store}-{month}",
            "cite": f"sales table train_eda.csv > {section} ({n['open_days']} store-days)", "numbers": n}
