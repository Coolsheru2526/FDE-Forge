"""Day 9 acceptance tests: the dashboard numbers (a1-a2 guided lab A, b1-b3 guided lab B). Do not change."""
from datetime import date

from src import dashboard_data as dd


def test_a1_kpi_tiles_all_rows(kept):
    tiles = dd.kpi_tiles(kept)
    assert list(tiles) == ["Sales per day", "Customers per day", "Sales per customer", "Store-days"]
    assert tiles == {"Sales per day": 7324, "Customers per day": 949, "Sales per customer": 7.72, "Store-days": 48115}
    assert isinstance(tiles["Sales per day"], int) and isinstance(tiles["Store-days"], int)


def test_a1_kpi_tiles_one_store(kept):
    assert dd.kpi_tiles(kept[kept["Store"] == 262])["Sales per day"] == 20719


def test_a2_change_vs_last_year(kept):
    assert dd.change_vs_last_year(kept, "2015-07") == 0.9
    assert dd.change_vs_last_year(kept[kept["Store"] == 1], "2015-07") == -1.1


def test_a2_no_last_year_gives_none(kept):
    assert dd.change_vs_last_year(kept, "2013-07") is None             # no 2012 data
    assert dd.change_vs_last_year(kept[kept["Store"] == 76], "2015-07") is None  # store 76: no Jul 2014


def test_b1_filter_one_store_and_dates(kept):
    out = dd.filter_sales(kept, 1, date(2015, 1, 1), date(2015, 7, 31))
    assert len(out) == 175 and set(out["Store"]) == {1}
    assert out["Date"].min().date() == date(2015, 1, 2) and out["Date"].max().date() == date(2015, 7, 31)


def test_b1_filter_all_stores_keeps_input(kept):
    before = len(kept)
    out = dd.filter_sales(kept, dd.ALL_STORES, date(2015, 7, 1), date(2015, 7, 31))
    assert len(out) == 1714 and out["Store"].nunique() == 62
    assert len(kept) == before


def test_b2_store_card(kept):
    assert dd.store_card(kept, 1) == {
        "Store type": "c", "Assortment": "a", "Competitor distance": "1,270 m",
        "In Promo2": "no", "Sales rank": "54 of 62",
    }
    assert dd.store_card(kept, 262)["Sales rank"] == "1 of 62"


def test_b2_store_card_unknown_distance(kept):
    card = dd.store_card(kept, 879)
    assert card["Competitor distance"] == "unknown" and card["In Promo2"] == "yes"


def test_b3_shortlist_adds_and_keeps_input():
    old = [1, 262]
    assert dd.add_to_shortlist(old, 76) == [1, 262, 76]
    assert old == [1, 262]
    assert dd.add_to_shortlist(old, 262) == [1, 262]


def test_b3_shortlist_drops_oldest():
    assert dd.add_to_shortlist([1, 2, 3, 4], 5) == [2, 3, 4, 5]
    assert dd.add_to_shortlist([1, 2], 3, limit=2) == [2, 3]
