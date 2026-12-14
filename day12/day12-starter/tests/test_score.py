"""Tests for the scorer. They run with no API key. Do not edit."""
from app.schemas import GroundedAnswer
from app.score import score_item

L = "sop_competition_and_reporting.md > Daily reporting"
IN = {"id": "t1", "question": "The sales upload failed tonight. What now?", "answerable": True,
      "chunks": [{"label": L, "score": 0.29, "text": "If the upload fails, call the IT service desk before 22:00."}]}
OUT = {"id": "t2", "question": "What is the share price?", "answerable": False, "chunks": IN["chunks"]}


def test_good_answer_has_no_problems():
    a = GroundedAnswer(answer=f"Call the IT service desk before 22:00 [{L}].", citations=[L], refused=False)
    assert score_item(IN, a)["hallucinations"] == []


def test_invented_number_is_flagged():
    a = GroundedAnswer(answer=f"Call before 10 pm [{L}].", citations=[L], refused=False)
    assert "H3" in score_item(IN, a)["hallucinations"][0]


def test_unknown_source_is_flagged():
    a = GroundedAnswer(answer="Call before 22:00 [it_manual.md > Uploads].", citations=["it_manual.md > Uploads"], refused=False)
    assert any("H1" in h for h in score_item(IN, a)["hallucinations"])


def test_no_citation_is_flagged():
    a = GroundedAnswer(answer="Call the IT service desk.", citations=[], refused=False)
    assert "H2 no citation" in score_item(IN, a)["hallucinations"]


def test_answering_without_support_is_flagged():
    a = GroundedAnswer(answer="It is 52 euros.", citations=[], refused=False)
    assert "H4" in score_item(OUT, a)["hallucinations"][0]


def test_refusing_answerable_is_over_refusal_not_hallucination():
    a = GroundedAnswer(answer="I can't answer that from the store documents.", citations=[], refused=True)
    r = score_item(IN, a)
    assert r["over_refusal"] and r["hallucinations"] == []


def test_broken_json_is_format_error():
    assert score_item(IN, None)["format_error"] is True
