"""Edge-case tests for validate_sales(). Reviewed: each test fails when its rule is broken.

Pattern in every test: Arrange (a tiny table), Act (call validate_sales), Assert (exact rows and reasons).
"""
import pandas as pd

from src.validate import validate_sales

COLUMNS = ["Store", "Date", "Sales", "Customers", "Open", "Promo"]
GOOD = [1, "2015-07-01", 5000, 500, 1, 1]


def make_rows(rows):
    return pd.DataFrame(rows, columns=COLUMNS)


def reason_of(rejects, position):
    return rejects.loc[position, "reason"]


def test_good_row_is_valid_and_unchanged():
    df = make_rows([GOOD])
    valid, rejects = validate_sales(df)
    assert len(valid) == 1 and len(rejects) == 0
    assert list(valid.columns) == COLUMNS


def test_duplicate_first_copy_valid_second_rejected():
    df = make_rows([GOOD, GOOD])
    valid, rejects = validate_sales(df)
    assert list(valid.index) == [0]
    assert list(rejects.index) == [1]
    assert reason_of(rejects, 1) == "duplicate store-date"


def test_missing_sales_is_rejected_not_lost():
    df = make_rows([GOOD, [2, "2015-07-01", None, 500, 1, 1]])
    valid, rejects = validate_sales(df)
    assert list(valid.index) == [0]
    assert list(rejects.index) == [1]
    assert reason_of(rejects, 1) == "missing value"


def test_missing_values_never_disappear():
    df = make_rows([[1, "2015-07-01", None, 500, 1, 1], [2, None, 4000, 400, 1, 0]])
    valid, rejects = validate_sales(df)
    assert len(valid) + len(rejects) == 2
    assert len(rejects) == 2


def test_day_first_date_is_rejected():
    df = make_rows([[1, "31/07/2015", 5000, 500, 1, 1]])
    valid, rejects = validate_sales(df)
    assert len(valid) == 0
    assert reason_of(rejects, 0) == "bad date"


def test_closed_day_with_zero_sales_stays_valid():
    df = make_rows([[1, "2015-07-05", 0, 0, 0, 0]])
    valid, rejects = validate_sales(df)
    assert len(valid) == 1 and len(rejects) == 0


def test_closed_day_with_sales_is_rejected():
    df = make_rows([[1, "2015-07-05", 120, 0, 0, 0]])
    _, rejects = validate_sales(df)
    assert reason_of(rejects, 0) == "closed but has sales"


def test_promo_two_is_rejected():
    df = make_rows([[1, "2015-07-01", 5000, 500, 1, 2]])
    valid, rejects = validate_sales(df)
    assert len(valid) == 0
    assert reason_of(rejects, 0) == "bad promo flag"


def test_promo_zero_and_one_are_valid():
    df = make_rows([[1, "2015-07-01", 5000, 500, 1, 0], [2, "2015-07-01", 5000, 500, 1, 1]])
    valid, _ = validate_sales(df)
    assert len(valid) == 2


def test_two_problems_give_two_reasons():
    df = make_rows([[1, "2015-07-01", 5000, 500, 1, 1], [1, "2015-07-01", 5000, 500, 1, 2]])
    _, rejects = validate_sales(df)
    assert reason_of(rejects, 1) == "bad promo flag; duplicate store-date"


# ---------- Added by the data-validation skill (Challenge 2) ----------

def test_closed_with_customers_is_rejected():
    _, rejects = validate_sales(make_rows([[1, "2015-07-05", 0, 3, 0, 0]]))
    assert reason_of(rejects, 0) == "closed but has customers"


def test_closed_with_no_customers_stays_valid():
    valid, _ = validate_sales(make_rows([[1, "2015-07-05", 0, 0, 0, 0]]))
    assert len(valid) == 1


def test_closed_with_sales_and_customers_gives_both_reasons():
    _, rejects = validate_sales(make_rows([[1, "2015-07-05", 120, 3, 0, 0]]))
    assert reason_of(rejects, 0) == "closed but has sales; closed but has customers"
