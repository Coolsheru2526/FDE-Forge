"""Behaviour lock for report.py. Do not edit."""
from pathlib import Path

import pandas as pd

from src.report import promo_uplift, weekly_sales_by_store

DATA = Path(__file__).parent.parent / "data" / "train_sample.csv"


def clean_df():
    df = pd.read_csv(DATA, dtype={"StateHoliday": str})
    df = df[df["Date"] != "31/07/2015"]          # the one bad date row
    return df.drop_duplicates().reset_index(drop=True)


def test_weekly_columns_and_order():
    out = weekly_sales_by_store(clean_df())
    assert list(out.columns) == ["Store", "Week", "TotalSales", "AvgCustomers"]
    assert out[["Store", "Week"]].values.tolist() == sorted(out[["Store", "Week"]].values.tolist())


def test_weekly_store_1_week_31():
    out = weekly_sales_by_store(clean_df())
    row = out[(out["Store"] == 1) & (out["Week"] == 31)].iloc[0]
    assert row["TotalSales"] == 5263 + 5020 + 4782 + 5011
    assert row["AvgCustomers"] == round((555 + 546 + 523 + 560) / 4, 1)


def test_weekly_skips_closed_days():
    out = weekly_sales_by_store(clean_df())
    assert len(out[out["Store"] == 3]) == 1      # 2 open days, same week
    assert out[out["Store"] == 262]["TotalSales"].sum() == 22710 + 20003 + 17420


def test_weekly_row_count():
    assert len(weekly_sales_by_store(clean_df())) == 7


def test_promo_uplift_locked_values():
    out = promo_uplift(clean_df()).set_index("Store")
    assert out.loc[262, "UpliftPct"] == 22.6
    assert list(out.reset_index().columns) == ["Store", "NoPromo", "Promo", "UpliftPct"]
