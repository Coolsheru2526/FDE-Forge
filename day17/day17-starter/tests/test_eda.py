"""Day 8 acceptance tests: Guided lab A (a1-a4) and Challenge 1 (c1a-c1e). Do not change."""
import pandas as pd

from src import eda


# ---- Guided lab A ----

def test_a1_load_rows_and_columns():
    df = eda.load_sales()
    assert df.shape == (56748, 18)
    assert pd.api.types.is_datetime64_any_dtype(df["Date"])
    assert set(df["StateHoliday"].unique()) == {"0", "a", "b", "c"}


def test_a1_load_joins_store_facts():
    df = eda.load_sales()
    store1 = df[df["Store"] == 1].iloc[0]
    assert store1["StoreType"] == "c" and store1["CompetitionDistance"] == 1270
    assert df["StoreType"].isna().sum() == 0


def test_a2_exclusion_log(raw):
    _, log = eda.apply_exclusions(raw)
    assert log == {"rows_in": 56748, "closed_days": 8630, "open_zero_sales": 3, "rows_kept": 48115}


def test_a2_kept_rows_are_open_with_sales(raw):
    kept, _ = eda.apply_exclusions(raw)
    assert (kept["Open"] == 1).all() and (kept["Sales"] > 0).all()
    assert len(raw) == 56748  # the input table is not changed


def test_a3_monthly_trend_shape(kept):
    out = eda.monthly_trend(kept)
    assert list(out.columns) == ["Month", "TotalSales", "StoreDays", "AvgSales"]
    assert len(out) == 31
    assert out["Month"].iloc[0] == "2013-01" and out["Month"].iloc[-1] == "2015-07"


def test_a3_monthly_trend_values(kept):
    out = eda.monthly_trend(kept).set_index("Month")
    assert out.loc["2014-12", "AvgSales"] == 9169
    assert out.loc["2014-12", "StoreDays"] == 1373
    assert out.loc["2013-01", "TotalSales"] == 10254155


def test_a4_weekday_pattern(kept):
    out = eda.weekday_pattern(kept)
    assert list(out.columns) == ["DayOfWeek", "Day", "StoreDays", "AvgSales"]
    assert list(out["Day"]) == ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    assert out.loc[0, "AvgSales"] == 8308
    assert out.loc[6, "StoreDays"] == 1218


# ---- Challenge 1 ----

def test_c1a_seasonal_pattern(kept):
    out = eda.seasonal_pattern(kept)
    assert list(out.columns) == ["MonthNum", "StoreDays", "AvgSales"]
    assert list(out["MonthNum"]) == list(range(1, 13))
    assert out.loc[11, "AvgSales"] == 9010
    assert out.loc[0, "AvgSales"] == 6834


def test_c1b_holiday_effect(kept):
    out = eda.holiday_effect(kept)
    assert list(out["Holiday"]) == ["Normal day", "School holiday", "State holiday"]
    assert list(out["StoreDays"]) == [38807, 9045, 263]
    assert list(out["AvgSales"]) == [7278, 7389, 11842]


def test_c1c_by_store_type(kept):
    out = eda.by_store_type(kept)
    assert list(out.columns) == ["StoreType", "Stores", "AvgSales", "AvgCustomers", "SalesPerCustomer"]
    b = out.set_index("StoreType").loc["b"]
    assert (b["Stores"], b["AvgSales"], b["AvgCustomers"], b["SalesPerCustomer"]) == (9, 10336, 2163, 4.78)
    assert list(out["Stores"]) == [22, 9, 13, 18]


def test_c1d_competition_bands(kept):
    out = eda.competition_bands(kept)
    assert list(out["Band"]) == ["under 500 m", "500 m to 2 km", "2 to 5 km", "over 5 km", "unknown"]
    assert list(out["Stores"]) == [11, 21, 12, 17, 1]
    assert list(out["AvgSales"]) == [8927, 7138, 7098, 6795, 3763]


def test_c1e_top_bottom_stores(kept):
    out = eda.top_bottom_stores(kept)
    assert list(out.columns) == ["Rank", "Store", "StoreType", "AvgSales"]
    assert list(out["Rank"]) == ["top"] * 5 + ["bottom"] * 5
    assert list(out["Store"]) == [262, 523, 335, 259, 769, 263, 879, 48, 864, 405]
    assert out.loc[0, "AvgSales"] == 20719


def test_c1e_top_bottom_n(kept):
    out = eda.top_bottom_stores(kept, n=2)
    assert list(out["Store"]) == [262, 523, 263, 879]
