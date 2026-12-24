"""Day 18, Challenge B: acceptance tests for rag/pipeline.py and prompts/rag_answer.md. Given: do not edit."""
import json
from pathlib import Path

import pytest

from app.schemas import REFUSAL, GroundedAnswer
from rag.pipeline import (
    CLARIFY,
    TEMPLATE,
    answer,
    build_prompt,
    check_answer,
    gather_evidence,
)
from rag.store import build_store

CHUNKS = Path("data/chunks/chunks.jsonl")
FACT_262 = "sales table train_eda.csv > Store 262, 2015-07 (31 store-days)"


@pytest.fixture(scope="module")
def store():
    if not CHUNKS.exists():
        pytest.skip("Run python -m scripts.ingest first (Day 17)")
    return build_store([json.loads(l) for l in CHUNKS.read_text(encoding="utf-8").splitlines() if l.strip()])


@pytest.fixture(scope="module")
def df():
    from src.dashboard_data import load_kept
    return load_kept()


def ev(cite, text):
    return {"cite": cite, "text": text, "source": cite.split(" ")[0], "section": "x"}


# ---- B1 evidence ----
def test_b1_document_question(store, df):
    found = gather_evidence("Can a store cancel a promo day?", store, df)
    assert found["route"] == "documents" and found["note"] is None
    assert found["evidence"][0]["cite"] == "promo_rules_2015.md > Daily Promo (version 2015)"
    assert len(found["evidence"]) == 3


def test_b1_number_question_gets_the_fact_first_then_documents(store, df):
    found = gather_evidence("What were store 262 sales in July 2015?", store, df, k=2)
    assert found["route"] == "sales + documents"
    assert found["evidence"][0]["cite"] == FACT_262
    assert len(found["evidence"]) == 3


def test_b1_unclear_number_question_asks_back(store, df):
    found = gather_evidence("What were store 262 sales last month?", store, df)
    assert found == {"route": "clarify", "evidence": [], "note": CLARIFY}


def test_b1_store_with_no_rows_says_so(store, df):
    found = gather_evidence("What were store 7 sales in July 2015?", store, df)
    assert found["route"] == "no data" and found["evidence"] == []
    assert "store 7" in found["note"] and "2015-07" in found["note"]


# ---- B2 prompt ----
def test_b2_every_evidence_line_has_its_citation():
    prompt = build_prompt("E:\n{evidence}\nQ: {question} {\"answer\": 1}", "Why?",
                          [ev("a.md > One", "First."), ev("b.md > Two", "Second.")])
    assert prompt == "E:\n[a.md > One] First.\n[b.md > Two] Second.\nQ: Why? {\"answer\": 1}"


def test_b2_template_has_both_slots():
    text = TEMPLATE.read_text(encoding="utf-8")
    assert "{evidence}" in text and "{question}" in text


# ---- B3 check ----
def test_b3_clean_answer_has_no_problems():
    e = [ev("a.md > One", "Call before 22:00.")]
    parsed = GroundedAnswer(answer="Call before 22:00 [a.md > One].", citations=["a.md > One"], refused=False)
    assert check_answer(parsed, e) == []


@pytest.mark.parametrize("answer_text, citations, problem", [
    ("Call before 22:00 [z.md > Nine].", ["z.md > Nine"], "unknown source: z.md > Nine"),
    ("Call before 22:00.", [], "no citation"),
    ("Call before 21:00 [a.md > One].", ["a.md > One"], "unsupported number: 21:00"),
    ("Sales were about 21,700 [a.md > One].", ["a.md > One"], "unsupported number: 21,700"),
])
def test_b3_each_problem_is_found(answer_text, citations, problem):
    parsed = GroundedAnswer(answer=answer_text, citations=citations, refused=False)
    assert problem in check_answer(parsed, [ev("a.md > One", "Call before 22:00.")])


def test_b3_a_number_from_an_uncited_line_is_unsupported():
    e = [ev("a.md > One", "Call before 22:00."), ev("b.md > Two", "Report above 20 euros.")]
    parsed = GroundedAnswer(answer="Call before 22:00. Report above 20 euros [a.md > One].",
                            citations=["a.md > One"], refused=False)
    assert check_answer(parsed, e) == ["unsupported number: 20"]


def test_b3_broken_reply_and_refusal():
    assert check_answer(None, []) == ["format: the reply is not a valid answer"]
    assert check_answer(GroundedAnswer(answer=REFUSAL, citations=[], refused=True), []) == []


# ---- B4 the whole pipeline, with your prompts/rag_answer.md and the stand-in model ----
def test_b4_document_answer_is_json_cited_and_clean(store, df):
    r = answer("When must I report a new rival store nearby?", store, df)
    assert r["parsed"] is not None, "The stand-in did not reply with JSON. Read rag/standin.py and your prompt."
    assert r["problems"] == []
    assert "within one week" in r["parsed"].answer


def test_b4_numbers_are_copied_exactly(store, df):
    r = answer("What were store 262 sales in July 2015?", store, df)
    assert r["parsed"] is not None and "21730" in r["parsed"].answer
    assert r["parsed"].citations == [FACT_262]
    assert r["problems"] == []


def test_b4_out_of_scope_is_refused(store, df):
    r = answer("What is the Rossmann share price today?", store, df)
    assert r["parsed"] is not None and r["parsed"].refused is True and r["parsed"].answer == REFUSAL


def test_b4_clarify_does_not_call_the_model(store, df):
    r = answer("What were store 262 sales last month?", store, df, provider="no-such-model")
    assert r["route"] == "clarify" and r["prompt"] == "" and r["parsed"].refused is True
