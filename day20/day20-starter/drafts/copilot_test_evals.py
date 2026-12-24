# Copilot Chat's first draft of an eval harness for rag/evals.py.
# Prompt used: "Write pytest tests for rag/evals.py. Cover claims, claim_supported, faithfulness,
# answer_relevance, context_precision and score."
# Saved as it came back. NOT reviewed yet. Challenge D: review every assertion before you trust it.
from rag.evals import answer_relevance, claim_supported, claims, context_precision, faithfulness, score

EVIDENCE = [
    {"cite": "promo_rules_2015.md > Daily Promo", "source": "promo_rules_2015.md", "section": "Daily Promo",
     "text": "Stores cannot cancel a Promo day themselves. Sales per day 21730 euros."},
    {"cite": "kpi_definitions.md > Sales per day", "source": "kpi_definitions.md", "section": "Sales per day",
     "text": "Sales per day is total sales divided by open days."},
]


def test_claims_returns_list():
    assert isinstance(claims("Stores cannot cancel. Sales are up."), list)


def test_claims_not_empty():
    assert len(claims("Stores cannot cancel a Promo day themselves. [promo_rules_2015.md > Daily Promo]")) > 0


def test_claim_supported():
    assert claim_supported("Stores cannot cancel a Promo day themselves.", EVIDENCE)


def test_faithfulness_in_range():
    value, _ = faithfulness("Stores cannot cancel a Promo day themselves.", EVIDENCE)
    assert 0 <= value <= 1


def test_faithfulness_made_up_number():
    value, bad = faithfulness("Sales per day 21370 euros.", EVIDENCE)
    assert value <= 1


def test_answer_relevance_is_float():
    assert isinstance(answer_relevance("Can a store cancel a promo day?", "Stores cannot cancel a Promo day."), float)


def test_context_precision_top_hit():
    expect = [{"source": "promo_rules_2015.md", "section": "Daily Promo"}]
    assert context_precision(EVIDENCE, expect) == 0.5


def test_score_has_keys():
    item = {"id": "T1", "kind": "answer", "question": "Can a store cancel a promo day?",
            "expect": [{"source": "promo_rules_2015.md", "section": "Daily Promo"}]}
    result = {"parsed": None, "raw": "Stores cannot cancel a Promo day themselves.", "evidence": EVIDENCE}
    out = score(item, result)
    assert "faithfulness" in out and "relevance" in out and "precision" in out
