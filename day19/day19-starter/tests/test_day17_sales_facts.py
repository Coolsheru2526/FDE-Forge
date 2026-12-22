"""Day 17, Challenge D: the client's acceptance tests for number answers. Do not change."""
from rag.sales_facts import is_number_question, parse_store_month, sales_fact


def test_d1_number_questions():
    assert is_number_question("What were store 262 sales in July 2015?")
    assert is_number_question("How many CUSTOMERS did Store 1 have in June 2015?")
    assert not is_number_question("Can store 262 run a promo before Christmas?")
    assert not is_number_question("What are total sales per day?")
    assert not is_number_question("How did store 262 sell in July 2015?")


def test_d2_parse_store_and_month():
    assert parse_store_month("What were store 262 sales in July 2015?") == (262, "2015-07")
    assert parse_store_month("store 1, march 2014, customers per day?") == (1, "2014-03")
    assert parse_store_month("What were store 262 sales last month?") is None
    assert parse_store_month("Sales in July 2015?") is None


def test_d3_store_262_july_2015(kept):
    fact = sales_fact(kept, 262, "2015-07")
    assert fact["numbers"] == {"open_days": 31, "sales_per_day": 21730, "customers_per_day": 3449, "promo_days": 13,
                               "promo_per_day": 22246, "plain_days": 18, "plain_per_day": 21357, "uplift": 4.2}
    assert fact["text"] == ("Store 262, 2015-07: 31 open days. Sales per day 21730 euros. Customers per day 3449. "
                            "Promo days 13, sales per day 22246. Non-promo days 18, sales per day 21357. Promo day uplift 4.2%.")
    assert fact["cite"] == "sales table train_eda.csv > Store 262, 2015-07 (31 store-days)"
    assert fact["id"] == "train_eda.csv#262-2015-07" and fact["doc_type"] == "sales"


def test_d3_no_rows_means_none_not_zero(kept):
    assert sales_fact(kept, 7, "2015-07") is None
    assert sales_fact(kept, 262, "2016-07") is None
