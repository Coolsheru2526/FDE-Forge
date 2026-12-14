"""Day 9: the numbers behind the dashboard.

Plain pandas, no Streamlit here, so the tests can check every number.
Stages today: D1 Data -> D2 KPIs -> D3 Charts -> D4 Page -> D5 Chat -> D6 Feedback
"""
import pandas as pd

from src.eda import apply_exclusions, load_sales

ALL_STORES = "All stores"


def load_kept() -> pd.DataFrame:
    """Given. D1 Data: the Day 8 table, open days with sales only (48,115 rows).

    The print shows in the terminal each time the CSV files are read from disk.
    """
    print("D1 Data: reading the sales files from disk")
    kept, _ = apply_exclusions(load_sales())
    return kept


# ---------- Guided lab A ----------

def kpi_tiles(df: pd.DataFrame) -> dict:
    """A1. D2 KPIs: the four headline numbers for the rows given.

    Return a dict with exactly these keys, in this order:
      "Sales per day"       average Sales per row, whole euros (int)
      "Customers per day"   average Customers per row, whole number (int)
      "Sales per customer"  total Sales / total Customers, 2 decimals (float)
      "Store-days"          number of rows (int)
    One row is one store on one open day, so "per day" means per store per day.
    """
    return {
        "Sales per day": int(round(df["Sales"].mean())),
        "Customers per day": int(round(df["Customers"].mean())),
        "Sales per customer": round(float(df["Sales"].sum() / df["Customers"].sum()), 2),
        "Store-days": int(len(df)),
    }


def change_vs_last_year(df: pd.DataFrame, month: str) -> float | None:
    """A2. D2 KPIs: is this month up or down on the same month last year?

    month is text "YYYY-MM". "2015-07" is compared with "2014-07".
    Use average Sales per row in each month, not total sales:
    some stores have no data for part of 2014 (Day 8).
    Return (this month / last year's month - 1) x 100, rounded to 1 decimal.
    Return None if either month has no rows.
    """
    months = df["Date"].dt.strftime("%Y-%m")
    year, mon = month.split("-")
    before = f"{int(year) - 1}-{mon}"
    now_rows, old_rows = df.loc[months == month, "Sales"], df.loc[months == before, "Sales"]
    if now_rows.empty or old_rows.empty:
        return None
    return round((now_rows.mean() / old_rows.mean() - 1) * 100, 1)


# ---------- Guided lab B ----------

def filter_sales(df: pd.DataFrame, store, start, end) -> pd.DataFrame:
    """B1. D4 Page: the rows the manager asked for.

    store is a store number, or ALL_STORES for every store.
    start and end are dates. Keep rows with start <= Date <= end (both days included).
    Return a new table. Do not change df.
    """
    keep = (df["Date"] >= pd.Timestamp(start)) & (df["Date"] <= pd.Timestamp(end))
    if store != ALL_STORES:
        keep &= df["Store"] == store
    return df[keep].copy()


def store_card(df: pd.DataFrame, store: int) -> dict:
    """B2. D4 Page: facts about one store, for the drill-down card.

    Return a dict with exactly these keys, in this order. All values are text.
      "Store type"           StoreType, e.g. "c"
      "Assortment"           Assortment, e.g. "a"
      "Competitor distance"  e.g. "1,270 m"; "unknown" if CompetitionDistance is blank
      "In Promo2"            "yes" if Promo2 == 1, else "no"
      "Sales rank"           e.g. "8 of 62": rank by average Sales per row over ALL rows in df,
                             1 = highest. 62 = number of stores in df.
    """
    row = df[df["Store"] == store].iloc[0]
    dist = row["CompetitionDistance"]
    per_store = df.groupby("Store")["Sales"].mean().sort_values(ascending=False)
    rank = list(per_store.index).index(store) + 1
    return {
        "Store type": str(row["StoreType"]),
        "Assortment": str(row["Assortment"]),
        "Competitor distance": "unknown" if pd.isna(dist) else f"{int(dist):,} m",
        "In Promo2": "yes" if row["Promo2"] == 1 else "no",
        "Sales rank": f"{rank} of {len(per_store)}",
    }


def add_to_shortlist(shortlist: list, store: int, limit: int = 4) -> list:
    """B3. D4 Page: the manager's shortlist of stores to compare.

    Return a NEW list with store added at the end.
    - If store is already in the list, return a copy with no change.
    - If the list would be longer than limit, drop the oldest store (the first one).
    Do not change the list passed in.
    """
    if store in shortlist:
        return list(shortlist)
    return (list(shortlist) + [store])[-limit:]


def compare_stores(df: pd.DataFrame, stores: list) -> pd.DataFrame:
    """Given. One row per store, in the order given, using kpi_tiles()."""
    rows = []
    for s in stores:
        part = df[df["Store"] == s]
        rows.append({"Store": s, "StoreType": part["StoreType"].iloc[0], **kpi_tiles(part)})
    return pd.DataFrame(rows)
