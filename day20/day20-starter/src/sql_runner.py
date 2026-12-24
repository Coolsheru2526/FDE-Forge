"""Day 11: run the team's SQL files on the store data. Written by the data team."""
import sqlite3
from pathlib import Path

import pandas as pd

from src.dashboard_data import load_kept

SQL_DIR = Path(__file__).parent.parent / "sql"
COLUMNS = ["Store", "Date", "DayOfWeek", "Sales", "Customers", "Promo",
           "StateHoliday", "SchoolHoliday", "StoreType", "Assortment"]


def connect_kept(df: pd.DataFrame | None = None) -> sqlite3.Connection:
    """Put the kept store-days into an in-memory SQLite table called store_days.

    Uses load_kept() unless a table is given. Dates become text YYYY-MM-DD, so SQL can compare them.
    Only the columns in COLUMNS are copied. Nothing is written to disk.
    """
    df = load_kept() if df is None else df
    table = df[COLUMNS].copy()
    table["Date"] = table["Date"].dt.strftime("%Y-%m-%d")
    conn = sqlite3.connect(":memory:")
    table.to_sql("store_days", conn, index=False)
    return conn


def run_query(name: str, params: dict, conn: sqlite3.Connection) -> pd.DataFrame:
    """Run sql/<name>.sql on conn with named parameters (for example {"store": 1}) and return the rows."""
    sql = (SQL_DIR / f"{name}.sql").read_text(encoding="utf-8")
    return pd.read_sql_query(sql, conn, params=params)
