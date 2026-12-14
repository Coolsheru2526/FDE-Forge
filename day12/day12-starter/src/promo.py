"""Day 8: promotion analysis, measured the way the client's promo rules say.

Client rule (data/docs/promo_rules.md > Measuring promotion impact):
"Compare promo days with similar non-promo days in the same store, excluding holidays.
Report results as associations, not causes."
"""
import pandas as pd


def naive_promo_gap(df: pd.DataFrame) -> pd.DataFrame:
    """Given. The plain comparison: average sales on all promo days vs all other days.

    Columns: Promo (0 or 1), StoreDays, AvgSales (whole euros).
    This mixes weekdays, Saturdays and holidays. Guided lab B shows why that misleads.
    """
    out = df.groupby("Promo").agg(StoreDays=("Sales", "size"), AvgSales=("Sales", "mean")).reset_index()
    out["AvgSales"] = out["AvgSales"].round(0).astype(int)
    return out


# ---------- Guided lab B ----------

def fair_days(df: pd.DataFrame) -> pd.DataFrame:
    """B1. Keep only days where a fair promo comparison is possible.

    - Monday to Friday only (DayOfWeek 1 to 5). Daily promos never run at weekends.
    - No state holiday (StateHoliday == "0").
    Return the filtered rows.
    """
    return df[(df["DayOfWeek"] <= 5) & (df["StateHoliday"] == "0")].copy()


def promo_lift_by_store(df: pd.DataFrame) -> pd.DataFrame:
    """B2. Promo lift for each store, comparing like with like.

    Use fair_days(df) first. Then, for each store and each weekday,
    lift = average promo sales / average non-promo sales - 1.
    A store's LiftPct = the mean of its 5 weekday lifts x 100, rounded to 1 decimal.
    Columns: Store, StoreType, Promo2, LiftPct. Sorted by LiftPct, highest first
    (ties: lower Store number first).
    """
    fair = fair_days(df)
    means = fair.groupby(["Store", "DayOfWeek", "Promo"])["Sales"].mean().unstack("Promo")
    lift = (means[1] / means[0] - 1).groupby("Store").mean()
    out = lift.rename("LiftPct").reset_index()
    out["LiftPct"] = (out["LiftPct"] * 100).round(1)
    facts = df[["Store", "StoreType", "Promo2"]].drop_duplicates()
    out = out.merge(facts, on="Store")[["Store", "StoreType", "Promo2", "LiftPct"]]
    return out.sort_values(["LiftPct", "Store"], ascending=[False, True]).reset_index(drop=True)


def lift_by_store_type(lifts: pd.DataFrame) -> pd.DataFrame:
    """B3. Does promo lift differ by store type?

    Input: the table from promo_lift_by_store().
    Columns: StoreType, Stores, MedianLiftPct, MinLiftPct, MaxLiftPct (1 decimal).
    Sorted by StoreType.
    """
    out = (
        lifts.groupby("StoreType")["LiftPct"]
        .agg(Stores="size", MedianLiftPct="median", MinLiftPct="min", MaxLiftPct="max")
        .reset_index()
    )
    for c in ["MedianLiftPct", "MinLiftPct", "MaxLiftPct"]:
        out[c] = out[c].round(1)
    return out


# ---------- Challenge 2 ----------

def promo2_comparison(df: pd.DataFrame) -> pd.DataFrame:
    """C2a. Do stores in Promo2 sell more or less than stores not in it?

    Group by StoreType and Promo2.
    Columns: StoreType, Promo2, Stores, AvgSales (whole euros).
    Then add one row per Promo2 value with StoreType "all".
    Sorted by StoreType ("a", "b", "c", "d", "all"), then Promo2 (0 then 1).
    """
    by_type = df.groupby(["StoreType", "Promo2"]).agg(Stores=("Store", "nunique"), AvgSales=("Sales", "mean"))
    overall = df.groupby("Promo2").agg(Stores=("Store", "nunique"), AvgSales=("Sales", "mean"))
    overall = overall.reset_index().assign(StoreType="all")
    out = pd.concat([by_type.reset_index(), overall], ignore_index=True)
    out = out[["StoreType", "Promo2", "Stores", "AvgSales"]]
    out["AvgSales"] = out["AvgSales"].round(0).astype(int)
    return out
