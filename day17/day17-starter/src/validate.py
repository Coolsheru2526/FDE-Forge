"""Validation of daily store rows (Day 6, extended on Day 11).

Day 11: the client added two rules (missing values, bad promo flag). The code below is
finished and correct. Your job today is to prove it with tests, not to change it.
"""
import pandas as pd

MIN_STORE, MAX_STORE = 1, 1115
NEEDED = ["Store", "Date", "Sales", "Customers", "Open", "Promo"]


def validate_sales(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Split rows into (valid_df, rejects_df). Never drop a row silently.

    A row is rejected, with this text in its "reason" column, when:
      "missing value"            any of Store, Date, Sales, Customers, Open, Promo is empty
      "bad date"                 Date is not a real date written YYYY-MM-DD
      "store out of range"       Store is not 1 to 1115
      "negative value"           Sales or Customers is below 0
      "closed but has sales"     Open is 0 and Sales is above 0
      "closed but has customers" Open is 0 and Customers is above 0
      "sales without customers"  Open is 1, Customers is 0 and Sales is above 0
      "bad promo flag"           Promo is not 0 or 1
      "duplicate store-date"     the same Store and Date came earlier (the first copy stays valid)
    A row that breaks several rules gets all its reasons, joined with "; ".
    A closed day with 0 sales is a normal day: it stays valid.

    rejects_df has every original column plus "reason".
    valid_df has the original columns only.
    len(valid_df) + len(rejects_df) == len(df). The input df is not changed.
    """
    reasons = pd.Series("", index=df.index)

    def flag(mask: pd.Series, text: str) -> None:
        reasons[mask] = reasons[mask].where(reasons[mask] == "", reasons[mask] + "; ") + text

    flag(df[NEEDED].isna().any(axis=1), "missing value")
    dates = pd.to_datetime(df["Date"], format="%Y-%m-%d", errors="coerce")
    flag(dates.isna() & df["Date"].notna(), "bad date")
    flag(~df["Store"].between(MIN_STORE, MAX_STORE) & df["Store"].notna(), "store out of range")
    flag((df["Sales"] < 0) | (df["Customers"] < 0), "negative value")
    flag((df["Open"] == 0) & (df["Sales"] > 0), "closed but has sales")
    flag((df["Open"] == 0) & (df["Customers"] > 0), "closed but has customers")
    flag((df["Open"] == 1) & (df["Customers"] == 0) & (df["Sales"] > 0), "sales without customers")
    flag(~df["Promo"].isin([0, 1]) & df["Promo"].notna(), "bad promo flag")
    flag(df.duplicated(subset=["Store", "Date"], keep="first"), "duplicate store-date")

    bad = reasons != ""
    valid = df[~bad].copy()
    rejects = df[bad].copy()
    rejects["reason"] = reasons[bad]
    return valid, rejects
