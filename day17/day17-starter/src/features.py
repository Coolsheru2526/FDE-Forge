"""Feature helpers built from store.csv."""
from datetime import date


def competition_open_months(on: date, since_month, since_year):
    """Months the nearest competitor has been open on date `on`.

    Blank month or year means unknown, so return None (not 0).
    A competitor that opens after `on` counts as 0 months.
    """
    if since_month is None or since_year is None:
        return None
    months = (on.year - int(since_year)) * 12 + (on.month - int(since_month))
    return max(months, 0)


def is_promo2_month(on: date, promo2: int, since_week, since_year, interval: str) -> bool:
    """True if the store runs its Promo2 restart in the month of `on`."""
    if promo2 != 1 or not interval:
        return False
    start = date.fromisocalendar(int(since_year), int(since_week), 1)
    if on < start:
        return False
    month = "Sept" if on.month == 9 else on.strftime("%b")  # Rossmann writes "Sept"
    return month in interval.split(",")
