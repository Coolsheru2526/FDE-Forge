"""Day 10 Challenges A and B: what each endpoint computes. The client's acceptance tests. Do not change."""
from datetime import date

from app.api_logic import ask_api, store_kpis
from app.chat_logic import OFFLINE_NOTE
from app.schemas import REFUSAL

STORE1 = {"store": 1, "start": "2015-01-01", "end": "2015-07-31", "sales_per_day": 4527,
          "customers_per_day": 531, "sales_per_customer": 8.52, "store_days": 175,
          "change_vs_last_year": -1.1}


def test_a1_store_1_kpis(kept):
    assert store_kpis(kept, 1, date(2015, 1, 1), date(2015, 7, 31)) == STORE1


def test_a1_keys_in_order(kept):
    assert list(store_kpis(kept, 1, date(2015, 1, 1), date(2015, 7, 31))) == list(STORE1)


def test_a1_store_not_in_data_gives_none(kept):
    assert store_kpis(kept, 7, date(2015, 1, 1), date(2015, 7, 31)) is None


def test_a1_no_open_days_gives_zeros(kept):
    out = store_kpis(kept, 1, date(2015, 1, 1), date(2015, 1, 1))  # New Year's Day: closed
    assert out["store_days"] == 0 and out["sales_per_day"] == 0 and out["change_vs_last_year"] is None


def test_b2_answer_with_sources():
    out = ask_api("Can I put on a promotion on a bank holiday?")
    assert out.refused is False
    assert out.sources == ["promo_rules.md > Holidays and promotions"]
    assert out.answer.startswith("No, not unless the regional manager approves it in writing")


def test_b2_refusal_has_no_sources():
    out = ask_api("What is the store manager's salary?")
    assert (out.answer, out.refused, out.sources) == (REFUSAL, True, [])


def test_b2_unknown_question_offline():
    out = ask_api("hello there", "replay")
    assert (out.answer, out.refused, out.sources) == (OFFLINE_NOTE, True, [])
