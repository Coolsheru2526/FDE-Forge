"""Store reports used by the client dashboard."""
import pandas as pd


def weekly_sales_by_store(df: pd.DataFrame) -> pd.DataFrame:
    """Total sales and average customers per store per ISO week, open days only."""
    open_days = df[df["Open"] == 1].copy()
    open_days["Week"] = pd.to_datetime(open_days["Date"], format="%Y-%m-%d").dt.isocalendar().week.astype(int)
    out = (
        open_days.groupby(["Store", "Week"])
        .agg(TotalSales=("Sales", "sum"), AvgCustomers=("Customers", "mean"))
        .reset_index()
    )
    out["AvgCustomers"] = out["AvgCustomers"].round(1)
    return out.sort_values(["Store", "Week"]).reset_index(drop=True)


# UAT-LOCKED: signed off by the client on 20 Nov 2026. Do not change.
def promo_uplift(df: pd.DataFrame) -> pd.DataFrame:
    """Average sales on promo vs non-promo open days, per store."""
    open_days = df[df["Open"] == 1]
    means = open_days.groupby(["Store", "Promo"])["Sales"].mean().unstack()
    means.columns = ["NoPromo", "Promo"]
    means["UpliftPct"] = ((means["Promo"] / means["NoPromo"] - 1) * 100).round(1)
    return means.reset_index()
