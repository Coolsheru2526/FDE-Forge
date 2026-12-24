"""Day 20, Challenge A: acceptance tests for rag/golden.py. Given: do not edit."""
from rag.golden import problems

GOOD = {"id": "N01", "question": "What is the store manager's salary?", "kind": "refuse"}
ANSWER = {"id": "X1", "question": "Can a store cancel a promo day?", "kind": "answer",
          "expect": [{"source": "promo_rules_2015.md", "section": "Daily Promo"}], "must_contain": ["cannot cancel"]}


def test_a1_good_items_have_no_problems():
    assert problems(GOOD, set()) == []
    assert problems(ANSWER, set()) == []


def test_a1_empty_question_is_allowed_for_edge_cases():
    assert problems({"id": "E01", "question": "", "kind": "refuse"}, set()) == []


def test_a1_missing_or_duplicate_id():
    assert problems({**GOOD, "id": ""}, set()) == ["no id"]
    assert problems(GOOD, {"N01"}) == ["duplicate id N01"]


def test_a1_question_must_be_text():
    assert problems({**GOOD, "question": None}, set()) == ["question must be text"]


def test_a1_unknown_kind():
    assert problems({**GOOD, "kind": "maybe"}, set()) == ["unknown kind: maybe"]


def test_a1_answer_needs_expect_and_must_contain():
    assert problems({**ANSWER, "expect": []}, set()) == ["an answer question needs expect"]
    assert problems({**ANSWER, "must_contain": []}, set()) == ["an answer question needs must_contain"]


def test_a1_refuse_must_not_expect_chunks():
    assert problems({**GOOD, "expect": ANSWER["expect"]}, set()) == ["a refuse question must not expect chunks"]
