"""Day 8: exploratory data analysis (EDA) of Rossmann sales.

Stages: E1 Load -> E2 Exclude -> E3 Group -> E4 Chart -> E5 Read -> E6 Write.
Every function returns a pandas DataFrame, so charts and the Day 9 dashboard can reuse it.
"""
import pandas as pd

TRAIN_PATH = "data/raw/train_eda.csv"
STORE_PATH = "data/raw/store_eda.csv"


# ---------- Guided lab A ----------

def load_sales(train_path: str = TRAIN_PATH, store_path: str = STORE_PATH) -> pd.DataFrame:
    """E1 Load. Read both CSV files and join store facts onto every store-day row.

    - Read StateHoliday as text, because it mixes "0" and letters a, b, c.
    - Turn Date into a real date (pandas datetime).
    - Left join on Store, so no sales row is lost.
    - Return the joined table: one row per store per day.
    """
    train = pd.read_csv(train_path, dtype={"StateHoliday": str})
    train["Date"] = pd.to_datetime(train["Date"], format="%Y-%m-%d")
    stores = pd.read_csv(store_path)
    return train.merge(stores, on="Store", how="left", validate="many_to_one")


def apply_exclusions(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """E2 Exclude. Keep only days a store was open and sold something.

    - Drop closed days (Open == 0). A closed store has 0 sales by rule.
    - Drop open days with Sales == 0. They are rare and look like data errors.
    - Return (kept rows, log). The log is a dict with these keys:
      "rows_in", "closed_days", "open_zero_sales", "rows_kept".
    """
    closed = df["Open"] == 0
    zero = (df["Open"] == 1) & (df["Sales"] == 0)
    kept = df[~closed & ~zero].copy()
    log = {
        "rows_in": len(df),
        "closed_days": int(closed.sum()),
        "open_zero_sales": int(zero.sum()),
        "rows_kept": len(kept),
    }
    return kept, log


def monthly_trend(df: pd.DataFrame) -> pd.DataFrame:
    """E3 Group. Sales trend over time, one row per calendar month.

    Columns: Month (text "YYYY-MM"), TotalSales, StoreDays, AvgSales.
    AvgSales = TotalSales / StoreDays, rounded to whole euros.
    Use AvgSales for the trend: some stores have no data for part of 2014,
    so TotalSales drops for a reason that has nothing to do with shoppers.
    """
    out = (
        df.assign(Month=df["Date"].dt.strftime("%Y-%m"))
        .groupby("Month")
        .agg(TotalSales=("Sales", "sum"), StoreDays=("Sales", "size"))
        .reset_index()
    )
    out["AvgSales"] = (out["TotalSales"] / out["StoreDays"]).round(0).astype(int)
    return out


def weekday_pattern(df: pd.DataFrame) -> pd.DataFrame:
    """E3 Group. Average sales for each day of the week.

    Columns: DayOfWeek (1 = Monday ... 7 = Sunday), Day (Mon ... Sun),
    StoreDays, AvgSales (rounded to whole euros). Sorted by DayOfWeek.
    """
    names = {1: "Mon", 2: "Tue", 3: "Wed", 4: "Thu", 5: "Fri", 6: "Sat", 7: "Sun"}
    out = (
        df.groupby("DayOfWeek")
        .agg(StoreDays=("Sales", "size"), AvgSales=("Sales", "mean"))
        .reset_index()
    )
    out["AvgSales"] = out["AvgSales"].round(0).astype(int)
    out.insert(1, "Day", out["DayOfWeek"].map(names))
    return out


# ---------- Challenge 1 ----------

def seasonal_pattern(df: pd.DataFrame) -> pd.DataFrame:
    """C1a. Average sales for each calendar month, all years together.

    Columns: MonthNum (1 ... 12), StoreDays, AvgSales (rounded to whole euros).
    Sorted by MonthNum.
    """
    out = (
        df.assign(MonthNum=df["Date"].dt.month)
        .groupby("MonthNum")
        .agg(StoreDays=("Sales", "size"), AvgSales=("Sales", "mean"))
        .reset_index()
    )
    out["AvgSales"] = out["AvgSales"].round(0).astype(int)
    return out


def holiday_effect(df: pd.DataFrame) -> pd.DataFrame:
    """C1b. Average sales by holiday type.

    Holiday labels: "State holiday" if StateHoliday is not "0",
    else "School holiday" if SchoolHoliday == 1, else "Normal day".
    Columns: Holiday, StoreDays, AvgSales (rounded to whole euros).
    Rows in this order: Normal day, School holiday, State holiday.
    """
    label = pd.Series("Normal day", index=df.index)
    label[df["SchoolHoliday"] == 1] = "School holiday"
    label[df["StateHoliday"] != "0"] = "State holiday"
    out = (
        df.assign(Holiday=label)
        .groupby("Holiday")
        .agg(StoreDays=("Sales", "size"), AvgSales=("Sales", "mean"))
        .reindex(["Normal day", "School holiday", "State holiday"])
        .reset_index()
    )
    out["AvgSales"] = out["AvgSales"].round(0).astype(int)
    return out


def by_store_type(df: pd.DataFrame) -> pd.DataFrame:
    """C1c. Compare the four store types.

    Columns: StoreType, Stores (count of distinct stores), AvgSales,
    AvgCustomers, SalesPerCustomer.
    AvgSales and AvgCustomers rounded to whole numbers.
    SalesPerCustomer = total sales / total customers, rounded to 2 decimals.
    Sorted by StoreType (a, b, c, d).
    """
    out = (
        df.groupby("StoreType")
        .agg(
            Stores=("Store", "nunique"),
            AvgSales=("Sales", "mean"),
            AvgCustomers=("Customers", "mean"),
            TotalSales=("Sales", "sum"),
            TotalCustomers=("Customers", "sum"),
        )
        .reset_index()
    )
    out["SalesPerCustomer"] = (out["TotalSales"] / out["TotalCustomers"]).round(2)
    out["AvgSales"] = out["AvgSales"].round(0).astype(int)
    out["AvgCustomers"] = out["AvgCustomers"].round(0).astype(int)
    return out.drop(columns=["TotalSales", "TotalCustomers"])


COMPETITION_BANDS = ["under 500 m", "500 m to 2 km", "2 to 5 km", "over 5 km", "unknown"]


def competition_bands(df: pd.DataFrame) -> pd.DataFrame:
    """C1d. Average sales by distance to the nearest competitor.

    Bands (CompetitionDistance in metres):
      under 500 m      : distance < 500
      500 m to 2 km    : 500 <= distance < 2000
      2 to 5 km        : 2000 <= distance < 5000
      over 5 km        : distance >= 5000
      unknown          : distance is blank
    Columns: Band, Stores, StoreDays, AvgSales (rounded to whole euros).
    Rows in the order of COMPETITION_BANDS. Leave out bands with no stores.
    """
    d = df["CompetitionDistance"]
    band = pd.Series("unknown", index=df.index)
    band[d < 500] = "under 500 m"
    band[(d >= 500) & (d < 2000)] = "500 m to 2 km"
    band[(d >= 2000) & (d < 5000)] = "2 to 5 km"
    band[d >= 5000] = "over 5 km"
    out = (
        df.assign(Band=band)
        .groupby("Band")
        .agg(Stores=("Store", "nunique"), StoreDays=("Sales", "size"), AvgSales=("Sales", "mean"))
        .reindex(COMPETITION_BANDS)
        .dropna()
        .reset_index()
    )
    out["Stores"] = out["Stores"].astype(int)
    out["StoreDays"] = out["StoreDays"].astype(int)
    out["AvgSales"] = out["AvgSales"].round(0).astype(int)
    return out


def top_bottom_stores(df: pd.DataFrame, n: int = 5) -> pd.DataFrame:
    """C1e. Store-level performance: the n best and n worst stores.

    Rank stores by average daily sales (open days only, as given).
    Columns: Rank ("top" or "bottom"), Store, StoreType, AvgSales (whole euros).
    Top rows first, best store first. Then bottom rows, worst store first.
    """
    per_store = (
        df.groupby(["Store", "StoreType"])["Sales"].mean().round(0).astype(int)
        .rename("AvgSales").reset_index()
    )
    top = per_store.sort_values(["AvgSales", "Store"], ascending=[False, True]).head(n)
    bottom = per_store.sort_values(["AvgSales", "Store"], ascending=[True, True]).head(n)
    out = pd.concat([top.assign(Rank="top"), bottom.assign(Rank="bottom")])
    return out[["Rank", "Store", "StoreType", "AvgSales"]].reset_index(drop=True)
