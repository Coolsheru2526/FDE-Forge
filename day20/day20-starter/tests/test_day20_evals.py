"""Day 20, Challenge B: acceptance tests for rag/evals.py. Given: do not edit."""
import pytest

from app.schemas import GroundedAnswer
from rag.evals import answer_relevance, claim_supported, claims, context_precision, faithfulness, score

EV = [
    {"cite": "promo_rules_2015.md > Daily Promo", "source": "promo_rules_2015.md", "section": "Daily Promo",
     "text": "A store-level Promo runs for a single day. Stores cannot cancel a Promo day themselves."},
    {"cite": "sales table train_eda.csv > Store 262, 2015-07 (31 store-days)", "source": "train_eda.csv",
     "section": "Store 262, 2015-07", "text": "Store 262, 2015-07: 31 open days. Sales per day 21730 euros."},
    {"cite": "kpi_definitions.md > Sales per day", "source": "kpi_definitions.md", "section": "Sales per day",
     "text": "Sales per day is total sales divided by open days."},
]


def test_b1_claims_split_by_sentence_and_drop_labels():
    text = "Stores cannot cancel a Promo day themselves. [promo_rules_2015.md > Daily Promo] Sales per day 21730 euros."
    assert claims(text) == ["Stores cannot cancel a Promo day themselves.", "Sales per day 21730 euros."]


def test_b1_lone_label_is_not_a_claim():
    assert claims("[promo_rules_2015.md > Daily Promo]") == []


def test_b2_copied_claim_is_supported():
    assert claim_supported("Stores cannot cancel a Promo day themselves.", EV)


def test_b2_changed_number_is_not_supported():
    assert not claim_supported("Sales per day 21370 euros.", EV)
    assert not claim_supported("Sales per day about 21,700 euros.", EV)


def test_b2_outside_knowledge_is_not_supported():
    assert not claim_supported("Customer numbers usually peak on Saturdays.", EV)


def test_b2_sixty_percent_bar():
    assert claim_supported("Stores cannot cancel promo.", EV)                 # 4 of 4 words found
    assert not claim_supported("Stores may run extra promo weekends.", EV)    # 2 of 6 found


def test_b3_faithfulness():
    text = "Stores cannot cancel a Promo day themselves. Sales per day 21730 euros. Sales are up 20%."
    assert faithfulness(text, EV) == (0.67, ["Sales are up 20%."])
    assert faithfulness("", EV) == (None, [])


def test_b3_answer_relevance():
    assert answer_relevance("cancel promo day", "Cancel promo day.") == 1.0
    assert answer_relevance("Can a store cancel a promo day?", "Till differences go to the area manager.") == 0.0
    assert answer_relevance("Can a store cancel a promo day?", "Stores cannot cancel a Promo day themselves.") == 0.61     # 3 shared words (cancel, promo, day) / (2.0 x 2.45)


def test_b3_context_precision():
    promo = [{"source": "promo_rules_2015.md", "section": "Daily Promo"}]
    kpi = [{"source": "kpi_definitions.md", "section": "Sales per day"}]
    both = promo + kpi
    assert context_precision(EV, promo) == 1.0
    assert context_precision(EV, kpi) == 0.33
    assert context_precision(EV, both) == 0.83        # (1/1 + 2/3) / 2
    assert context_precision(EV, []) is None
    assert context_precision(EV[1:2], promo) == 0.0


def _result(text, refused=False):
    return {"parsed": GroundedAnswer(answer=text, citations=[], refused=refused), "raw": text, "evidence": EV}


def test_b4_score_answer_question():
    item = {"id": "T1", "kind": "answer", "question": "Can a store cancel a promo day?",
            "expect": [{"source": "promo_rules_2015.md", "section": "Daily Promo"}]}
    out = score(item, _result("Stores cannot cancel a Promo day themselves. Promo days lift sales by 20%."))
    assert out["faithfulness"] == 0.5
    assert out["unsupported"] == ["Promo days lift sales by 20%."]
    assert out["precision"] == 1.0
    assert out["refusal_ok"] is True and out["refused"] is False
    assert out["relevance"] == pytest.approx(0.67, abs=0.01)


def test_b4_score_wrong_refusal():
    item = {"id": "T2", "kind": "answer", "question": "Can a store cancel a promo day?",
            "expect": [{"source": "promo_rules_2015.md", "section": "Daily Promo"}]}
    out = score(item, _result("I can't answer that from the store documents.", refused=True))
    assert out["refusal_ok"] is False and out["faithfulness"] is None


def test_b4_score_refuse_question():
    item = {"id": "N1", "kind": "refuse", "question": "What is the store manager's salary?"}
    assert score(item, _result("I can't answer that from the store documents.", refused=True))["refusal_ok"] is True
    answered = score(item, _result("Stores cannot cancel a Promo day themselves."))
    assert answered["refusal_ok"] is False
    assert answered["faithfulness"] is None and answered["relevance"] is None
