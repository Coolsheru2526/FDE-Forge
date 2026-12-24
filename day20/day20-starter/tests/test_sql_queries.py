"""Added by the sql-quality-check skill (Challenge 2): each query gives the same numbers as pandas."""
import pytest

from src.dashboard_data import load_kept
from src.sql_runner import connect_kept, run_query


@pytest.fixture(scope="module")
def kept_and_conn():
    kept = load_kept()
    return kept, connect_kept(kept)


def test_store_month_sales_matches_pandas(kept_and_conn):
    kept, conn = kept_and_conn
    got = run_query("store_month_sales", {"store": 1}, conn)
    rows = kept[(kept["Store"] == 1) & (kept["Date"] >= "2015-01-01")]
    want = rows.groupby(rows["Date"].dt.strftime("%Y-%m"))["Sales"].mean().round(2)
    assert list(got["month"]) == list(want.index) == ["2015-01", "2015-02", "2015-03", "2015-04",
                                                       "2015-05", "2015-06", "2015-07"]
    # SQLite and pandas round a final 5 differently (4443.125), so allow 1 cent.
    assert list(got["sales_per_day"]) == pytest.approx(list(want), abs=0.011)
    assert got.loc[got["month"] == "2015-07", "sales_per_day"].item() == 4491.33


def test_promo_share_matches_pandas(kept_and_conn):
    kept, conn = kept_and_conn
    got = run_query("promo_share", {}, conn)
    rows = kept[kept["Date"].dt.year == 2015]
    want = (rows.groupby("StoreType")["Promo"].mean() * 100).round(1)
    assert list(got["StoreType"]) == ["a", "b", "c", "d"]
    assert list(got["promo_share"]) == list(want) == [46.6, 40.1, 47.0, 46.8]
