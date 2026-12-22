"""Day 8: run the EDA end to end, print every table and save every chart.

Run:  python -m src.eda_report            (all parts)
      python -m src.eda_report --part A   (only one part: A, C1, B or C2)
Parts you have not built yet print "not built yet".
"""
import argparse

import pandas as pd

from src import charts, eda, promo

pd.set_option("display.width", 120)


def show(title, table):
    print(f"\n== {title} ==")
    print(table.to_string(index=False))


def part_a(df):
    kept, log = eda.apply_exclusions(df)
    print("\n== Exclusions ==")
    for k, v in log.items():
        print(f"{k:16} {v:>7,}")
    trend = eda.monthly_trend(kept)
    show("Monthly trend (first 3 and last 3 months)", pd.concat([trend.head(3), trend.tail(3)]))
    charts.save(charts.line(trend, "Month", "AvgSales", "Average sales per open store-day, by month"), "a1_monthly_trend")
    charts.save(charts.line(trend, "Month", "TotalSales", "Total sales by month (careful: store count changes)"), "a2_monthly_total")
    week = eda.weekday_pattern(kept)
    show("Weekday pattern", week)
    charts.save(charts.bar(week, "Day", "AvgSales", "Average sales by day of week"), "a3_weekday")
    return kept


def part_c1(kept):
    season = eda.seasonal_pattern(kept)
    show("Seasonal pattern", season)
    charts.save(charts.bar(season, "MonthNum", "AvgSales", "Average sales by calendar month"), "c1a_season")
    hol = eda.holiday_effect(kept)
    show("Holiday effect", hol)
    charts.save(charts.bar(hol, "Holiday", "AvgSales", "Average sales by holiday type"), "c1b_holiday")
    types = eda.by_store_type(kept)
    show("Store types", types)
    charts.save(charts.bar(types, "StoreType", "AvgSales", "Average sales by store type"), "c1c_store_type")
    comp = eda.competition_bands(kept)
    show("Competition distance", comp)
    charts.save(charts.bar(comp, "Band", "AvgSales", "Average sales by distance to nearest competitor"), "c1d_competition")
    tb = eda.top_bottom_stores(kept)
    show("Top and bottom 5 stores", tb)
    charts.save(charts.bar(tb.assign(Store=tb["Store"].astype(str)), "Store", "AvgSales", "Top and bottom 5 stores", color="Rank"), "c1e_top_bottom")


def part_b(kept):
    show("Plain promo comparison (all days mixed)", promo.naive_promo_gap(kept))
    print(f"\nFair days kept: {len(promo.fair_days(kept)):,} of {len(kept):,}")
    lifts = promo.promo_lift_by_store(kept)
    show("Promo lift by store (top 5 and bottom 5)", pd.concat([lifts.head(5), lifts.tail(5)]))
    print(f"\nMedian store lift: {lifts['LiftPct'].median():.1f}%")
    charts.save(charts.bar(lifts.assign(Store=lifts["Store"].astype(str)), "Store", "LiftPct", "Promo lift % by store (fair comparison)", color="StoreType"), "b2_lift_by_store")
    by_type = promo.lift_by_store_type(lifts)
    show("Promo lift by store type", by_type)
    charts.save(charts.bar(by_type, "StoreType", "MedianLiftPct", "Median promo lift % by store type"), "b3_lift_by_type")


def part_c2(kept):
    p2 = promo.promo2_comparison(kept)
    show("Promo2 vs no Promo2", p2)
    p2 = p2.assign(Promo2=p2["Promo2"].map({0: "not in Promo2", 1: "in Promo2"}))
    fig = charts.bar(p2, "StoreType", "AvgSales", "Average sales: Promo2 vs not", color="Promo2")
    if fig is not None:
        fig.update_layout(barmode="group")
    charts.save(fig, "c2a_promo2")


def run(name, fn, arg, where):
    try:
        return fn(arg)
    except NotImplementedError:
        print(f"\n== {name}: not built yet ({where}) ==")
        return None


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--part", choices=["A", "C1", "B", "C2"])
    args = parser.parse_args(argv)
    try:
        df = eda.load_sales()
    except NotImplementedError:
        print("== Load: not built yet (Guided lab A, step A1) ==")
        return
    print(f"Loaded {len(df):,} store-days for {df['Store'].nunique()} stores, "
          f"{df['Date'].min():%d %b %Y} to {df['Date'].max():%d %b %Y}")
    if args.part in (None, "A"):
        kept = run("Part A", part_a, df, "Guided lab A")
    else:
        kept = run("Part A", lambda d: eda.apply_exclusions(d)[0], df, "Guided lab A")
    if kept is None:
        return
    for part, fn, where in [("C1", part_c1, "Challenge 1"), ("B", part_b, "Guided lab B"), ("C2", part_c2, "Challenge 2")]:
        if args.part in (None, part):
            run(f"Part {part}", fn, kept, where)
    print(f"\nCharts saved in {charts.CHART_DIR}/ . Open them in your browser.")


if __name__ == "__main__":
    main()
