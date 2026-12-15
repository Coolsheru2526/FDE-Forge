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
    raise NotImplementedError("D1: replace this line with your code")


def parse_store_month(question: str) -> tuple[int, str] | None:
    """D2. The store number and month asked about, as (262, "2015-07").

    - Store: the number after the word "store" (any case).
    - Month: a full month name from MONTHS (any case) followed by a 4-digit year, for example "July 2015".
    - Return None if either is missing.
    """
    raise NotImplementedError("D2: replace this line with your code")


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
    raise NotImplementedError("D3: replace this line with your code")
