"""Day 18, Challenge C: acceptance tests for rag/baseline.py. Given: do not edit."""
import pytest

from app.schemas import REFUSAL, GroundedAnswer
from rag.baseline import grade, load_golden, summarise

FACT = {"cite": "sales table train_eda.csv > Store 1, 2015-07 (27 store-days)", "source": "train_eda.csv",
        "section": "Store 1, 2015-07", "text": "Store 1, 2015-07: 27 open days. Sales per day 4491 euros."}
DOC = {"cite": "kpi_definitions.md > Promo day uplift (version 3)", "source": "kpi_definitions.md",
       "section": "Promo day uplift", "text": "It is an association, not proof."}
ITEM = {"id": "T1", "question": "q", "kind": "answer", "route": "sales + documents",
        "expect": [{"source": "train_eda.csv", "section": "Store 1, 2015-07"},
                   {"source": "kpi_definitions.md", "section": "Promo day uplift"}],
        "must_contain": ["4491", "association"]}


def result(route="sales + documents", evidence=(FACT, DOC), answer_text="4491 euros. An Association.",
           citations=(FACT["cite"], DOC["cite"]), refused=False, problems=()):
    parsed = None if answer_text is None else GroundedAnswer(answer=answer_text, citations=list(citations), refused=refused)
    return {"route": route, "evidence": list(evidence), "parsed": parsed, "problems": list(problems)}


def test_c0_golden_set_has_50_questions():
    golden = load_golden()
    assert len(golden) == 50 and len({g["id"] for g in golden}) == 50


@pytest.mark.parametrize("kwargs, stage", [
    ({}, "pass"),
    ({"route": "documents"}, "route"),
    ({"evidence": (DOC,)}, "search"),
    ({"answer_text": "4491 euros."}, "answer"),
    ({"answer_text": None}, "answer"),
    ({"refused": True}, "answer"),
    ({"citations": (FACT["cite"],)}, "citation"),
    ({"problems": ("unsupported number: 20",)}, "citation"),
    ({"route": "documents", "evidence": (DOC,), "answer_text": None}, "route"),
])
def test_c1_blame_the_first_stage_that_fails(kwargs, stage):
    g = grade(ITEM, result(**kwargs))
    assert g["id"] == "T1" and g["stage"] == stage


def test_c1_must_contain_ignores_case():
    assert grade(ITEM, result(answer_text="4491 EUROS, ASSOCIATION"))["stage"] == "pass"


def test_c1_refuse_and_clarify_items():
    refuse = {"id": "T2", "question": "q", "kind": "refuse", "route": "documents", "expect": [], "must_contain": []}
    said_no = result(route="documents", evidence=(DOC,), answer_text=REFUSAL, citations=(), refused=True)
    assert grade(refuse, said_no)["stage"] == "pass"
    answered = result(route="documents", evidence=(DOC,), answer_text="Yes [x]", citations=(DOC["cite"],))
    assert grade(refuse, answered)["stage"] == "answer"
    clarify = {**refuse, "kind": "clarify", "route": "clarify"}
    asked = result(route="clarify", evidence=(), answer_text="Which store?", citations=(), refused=True)
    assert grade(clarify, asked)["stage"] == "pass"


def test_c1_grade_has_one_flag_per_stage():
    g = grade(ITEM, result())
    assert {k: g[k] for k in ("route", "search", "answer", "citation")} == {
        "route": True, "search": True, "answer": True, "citation": True}


def test_c2_summary():
    grades = [{"stage": s} for s in ["pass", "pass", "pass", "search", "answer", "citation", "route", "pass"]]
    assert summarise(grades) == {"questions": 8, "pass": 4, "route": 1, "search": 1, "answer": 1,
                                 "citation": 1, "score": 0.5}
    assert summarise([])["score"] == 0.0
