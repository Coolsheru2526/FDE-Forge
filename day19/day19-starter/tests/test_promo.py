"""Day 8 acceptance tests: Guided lab B (b1-b3) and Challenge 2 (c2a). Do not change."""
from src import promo


def test_given_naive_promo_gap(kept):
    out = promo.naive_promo_gap(kept)
    assert list(out["AvgSales"]) == [6498, 8391]


def test_b1_fair_days(kept):
    out = promo.fair_days(kept)
    assert len(out) == 38639
    assert out["DayOfWeek"].max() == 5
    assert (out["StateHoliday"] == "0").all()


def test_b2_promo_lift_by_store(kept):
    out = promo.promo_lift_by_store(kept)
    assert list(out.columns) == ["Store", "StoreType", "Promo2", "LiftPct"]
    assert len(out) == 62
    assert (out.loc[0, "Store"], out.loc[0, "LiftPct"]) == (368, 74.7)
    assert (out.iloc[-1]["Store"], out.iloc[-1]["LiftPct"]) == (353, 10.7)


def test_b2_median_lift(kept):
    out = promo.promo_lift_by_store(kept)
    assert round(out["LiftPct"].median(), 1) == 33.9
    assert (out["LiftPct"] > 0).all()


def test_b3_lift_by_store_type(kept):
    out = promo.lift_by_store_type(promo.promo_lift_by_store(kept))
    assert list(out.columns) == ["StoreType", "Stores", "MedianLiftPct", "MinLiftPct", "MaxLiftPct"]
    assert list(out["MedianLiftPct"]) == [32.8, 14.4, 39.0, 44.9]
    assert list(out["Stores"]) == [22, 9, 13, 18]


def test_c2a_promo2_comparison(kept):
    out = promo.promo2_comparison(kept)
    assert list(out.columns) == ["StoreType", "Promo2", "Stores", "AvgSales"]
    assert list(out["StoreType"]) == ["a", "a", "b", "b", "c", "c", "d", "d", "all", "all"]
    assert list(out["Promo2"]) == [0, 1] * 5
    assert list(out.iloc[-2:]["AvgSales"]) == [8136, 6680]
    assert list(out.iloc[-2:]["Stores"]) == [27, 35]
