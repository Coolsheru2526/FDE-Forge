"""Client acceptance tests for validate_sales(). Do not edit."""
from pathlib import Path

import pandas as pd
import pytest

from src.validate import validate_sales

DATA = Path(__file__).parent.parent / "data" / "train_sample.csv"


@pytest.fixture
def df():
    return pd.read_csv(DATA, dtype={"StateHoliday": str})


def reasons_for(rejects, store, date):
    rows = rejects[(rejects["Store"] == store) & (rejects["Date"] == date)]
    return " | ".join(rows["reason"].astype(str))


def test_returns_two_dataframes(df):
    valid, rejects = validate_sales(df)
    assert isinstance(valid, pd.DataFrame) and isinstance(rejects, pd.DataFrame)


def test_no_row_is_lost(df):
    valid, rejects = validate_sales(df)
    assert len(valid) + len(rejects) == len(df) == 30


def test_exactly_six_rejects(df):
    valid, rejects = validate_sales(df)
    assert len(rejects) == 6
    assert len(valid) == 24


def test_closed_days_are_kept(df):
    valid, _ = validate_sales(df)
    closed = valid[(valid["Open"] == 0) & (valid["Sales"] == 0)]
    assert len(closed) == 6


def test_reject_reasons(df):
    _, rejects = validate_sales(df)
    assert "reason" in rejects.columns
    assert "bad date" in reasons_for(rejects, 1, "31/07/2015")
    assert "closed but has sales" in reasons_for(rejects, 3, "2015-07-31")
    assert "negative value" in reasons_for(rejects, 7, "2015-07-29")
    assert "sales without customers" in reasons_for(rejects, 7, "2015-07-31")
    assert "store out of range" in reasons_for(rejects, 1200, "2015-07-27")
    assert "duplicate store-date" in reasons_for(rejects, 2, "2015-07-29")


def test_first_copy_of_duplicate_is_valid(df):
    valid, _ = validate_sales(df)
    assert len(valid[(valid["Store"] == 2) & (valid["Date"] == "2015-07-29")]) == 1


def test_sunday_trading_store_is_valid(df):
    valid, _ = validate_sales(df)
    assert len(valid[(valid["Store"] == 262) & (valid["Date"] == "2015-08-02")]) == 1


def test_valid_has_original_columns_only(df):
    valid, _ = validate_sales(df)
    assert list(valid.columns) == list(df.columns)


def test_input_is_not_changed(df):
    before = df.copy()
    validate_sales(df)
    pd.testing.assert_frame_equal(df, before)
