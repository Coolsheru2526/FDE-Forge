"""Tests for features.py. Do not edit."""
from datetime import date

from src.features import competition_open_months, is_promo2_month


def test_competition_months_basic():
    assert competition_open_months(date(2015, 7, 31), 9, 2008) == 82


def test_competition_unknown_is_none():
    assert competition_open_months(date(2015, 7, 31), None, None) is None


def test_competition_future_opening_is_zero():
    assert competition_open_months(date(2015, 3, 1), 4, 2015) == 0


def test_promo2_on_start_day_counts():
    # store 7: Promo2SinceWeek 31 of 2015 starts Monday 27 July 2015
    assert is_promo2_month(date(2015, 7, 27), 1, 31, 2015, "Jan,Apr,Jul,Oct") is True


def test_promo2_before_start_is_false():
    assert is_promo2_month(date(2015, 7, 20), 1, 31, 2015, "Jan,Apr,Jul,Oct") is False


def test_promo2_wrong_month_is_false():
    assert is_promo2_month(date(2015, 8, 3), 1, 31, 2015, "Jan,Apr,Jul,Oct") is False


def test_promo2_september_spelling():
    assert is_promo2_month(date(2014, 9, 1), 1, 1, 2013, "Mar,Jun,Sept,Dec") is True


def test_no_promo2_is_false():
    assert is_promo2_month(date(2015, 7, 27), 0, None, None, "") is False
