"""Day 12: the client's checks for Sprint 1 integration. UAT-locked: do not change.

  python -m pytest -q tests/test_day12_checks.py -k test_a_      Challenge A
  python -m pytest -q tests/test_day12_checks.py -k test_b_      Challenge B
  python -m pytest -q tests/test_day12_checks.py -k test_done_   Challenge 1
"""
from pathlib import Path

import httpx
import pandas as pd
import pytest

from app.api_client import StoreApi
from app.api_schemas import AskOut
from app.schemas import REFUSAL

TEST_KEY = "test-key-1"
Q01 = "Can I put on a promotion on a bank holiday?"
Q20 = "What does StateHoliday b stand for?"
Q24 = "What does a blank CompetitionDistance mean?"
O3 = "What is Rossmann's share price today?"
NEW = "Can I run a promotion on Easter Sunday?"
KEYS = ["answer", "refused", "sources", "top_score", "paragraphs", "model_called"]


@pytest.fixture
def api(client):
    return StoreApi("http://testserver", TEST_KEY, http=client)


# ---------- Challenge A ----------

def test_a_1_answer_without_source_becomes_refusal():
    from app.flow import must_have_source
    out = must_have_source(AskOut(answer="It usually means no competitor.", refused=False, sources=[]))
    assert out.model_dump() == {"answer": REFUSAL, "refused": True, "sources": []}
    good = AskOut(answer="No [promo_rules.md > Promo2].", refused=False, sources=["promo_rules.md > Promo2"])
    assert must_have_source(good) == good
    already = AskOut(answer="Offline.", refused=True, sources=[])
    assert must_have_source(already) == already


def test_a_2_answered_question_is_traced():
    from app.flow import ask_traced
    out = ask_traced(Q01)
    assert list(out) == KEYS
    assert out["refused"] is False and out["model_called"] is True
    assert out["sources"] == ["promo_rules.md > Holidays and promotions"]
    assert out["top_score"] == 0.457
    assert out["paragraphs"] == ["promo_rules.md > Holidays and promotions",
                                 "promo_rules.md > Prohibited practices", "data_dictionary.md > StateHoliday"]


def test_a_2_low_score_refused_before_the_model():
    from app.flow import ask_traced
    out = ask_traced(O3)
    assert (out["answer"], out["refused"], out["sources"]) == (REFUSAL, True, [])
    assert (out["top_score"], out["model_called"]) == (0.187, False)


def test_a_2_gate_follows_min_score():
    from app.flow import ask_traced
    assert ask_traced(O3, min_score=0.0)["model_called"] is True
    assert ask_traced(Q01, min_score=0.5)["model_called"] is False
    assert ask_traced(Q20)["model_called"] is False


def test_a_2_no_source_refused_after_the_model():
    from app.flow import ask_traced
    out = ask_traced(Q24)
    assert (out["refused"], out["sources"], out["model_called"]) == (True, [], True)


def test_a_2_new_question_offline_is_not_a_model_call():
    from app.chat_logic import OFFLINE_NOTE
    from app.flow import ask_traced
    out = ask_traced(NEW)
    assert (out["answer"], out["refused"], out["model_called"]) == (OFFLINE_NOTE, True, False)
    assert out["top_score"] == 0.381


def test_a_3_ask_goes_through_the_flow(client):
    assert client.post("/ask", json={"question": Q24}).json() == {"answer": REFUSAL, "refused": True, "sources": []}
    assert client.post("/ask", json={"question": Q01}).json()["sources"] == ["promo_rules.md > Holidays and promotions"]


def test_a_3_trace_endpoint(client, anon):
    r = client.post("/ask/trace", json={"question": O3})
    assert r.status_code == 200
    assert list(r.json()) == KEYS and r.json()["model_called"] is False
    assert anon.post("/ask/trace", json={"question": O3}).status_code == 401
    assert client.post("/ask/trace", json={"qustion": O3}).status_code == 422


def test_a_4_end_to_end_tests_written():
    path = Path("tests/test_end_to_end.py")
    assert path.exists(), "Create tests/test_end_to_end.py"
    text = path.read_text(encoding="utf-8")
    assert text.count("def test_") >= 3, "Write at least 3 end-to-end tests"
    assert "/ask" in text, "End-to-end tests call the API, not the functions"


# ---------- Challenge B ----------

def test_b_1_parts_all_ok():
    from app.flow import parts_status
    df = pd.DataFrame({"Store": [1, 1, 2], "Sales": [5, 6, 7]})
    assert parts_status(df, ["k1"])["parts"]["keys"]["detail"] == "1 key set"
    out = parts_status(df, ["k1", "k2"])
    assert out == {"status": "ok", "parts": {
        "data": {"ok": True, "detail": "2 stores, 3 rows"},
        "search": {"ok": True, "detail": "40 paragraphs"},
        "prompt": {"ok": True, "detail": "grounded_answer.md"},
        "model": {"ok": True, "detail": "replay: 33 saved questions"},
        "keys": {"ok": True, "detail": "2 keys set"}}}


def test_b_1_parts_degraded():
    from app.flow import parts_status
    out = parts_status(pd.DataFrame({"Store": [], "Sales": []}), [])
    assert out["status"] == "degraded"
    assert out["parts"]["data"] == {"ok": False, "detail": "no rows"}
    assert out["parts"]["keys"] == {"ok": False, "detail": "no keys set"}


def test_b_1_parts_model_key_missing(monkeypatch):
    from app import flow

    def no_key(provider):
        raise RuntimeError("ANTHROPIC_API_KEY is not set.")
    monkeypatch.setattr(flow, "get_api_key", no_key)
    out = flow.parts_status(pd.DataFrame({"Store": [1], "Sales": [5]}), ["k1"], "anthropic")
    assert out["parts"]["model"] == {"ok": False, "detail": "anthropic: key missing"}
    assert out["status"] == "degraded"


def test_b_1_parts_endpoint(client, anon):
    r = client.get("/health/parts")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["parts"]["data"]["detail"] == "62 stores, 48,115 rows"
    assert body["parts"]["keys"]["detail"] == "2 keys set"
    assert TEST_KEY not in r.text
    assert anon.get("/health/parts").status_code == 401


def test_b_2_status_line(api):
    from app.flow import api_status_line
    assert api_status_line(api) == "API: up (62 stores, 48,115 rows)"
    down = StoreApi("http://127.0.0.1:9", TEST_KEY)
    assert api_status_line(down) == "API: not running. Start it with: python -m uvicorn app.api:app"
    broken = httpx.Client(transport=httpx.MockTransport(lambda req: httpx.Response(500, json={"detail": "boom"})))
    assert api_status_line(StoreApi("http://x", TEST_KEY, http=broken)) == "API: error 500"


def test_b_3_dashboard_asks_through_the_api():
    st_testing = pytest.importorskip("streamlit.testing.v1")
    at = st_testing.AppTest.from_file("../app/dashboard.py", default_timeout=60)
    at.run()
    assert not at.exception, at.exception
    assert any(c.value.startswith("API: ") for c in at.sidebar.caption), "No API status line in the sidebar"
    at.text_input(key="ask").set_value(Q01).run()
    at.button(key="ask_btn").click().run()
    assert not at.exception, at.exception
    shown = " ".join(m.value for m in at.markdown)
    assert "The store API is not running" in shown or "promo_rules.md > Holidays and promotions" in shown
    source = Path("app/dashboard.py").read_text(encoding="utf-8")
    assert "reply_text(" in source and "answer_question(" not in source


def test_b_4_smoke_all_pass(api):
    from app.smoke import smoke
    out = smoke(api)
    assert [name for name, _, _ in out] == ["health", "parts", "kpis", "answer", "refusal", "wrong key"]
    assert all(ok for _, ok, _ in out), out
    assert [d for _, _, d in out] == ["62 stores, 48,115 rows", "all parts ok", "store 1: 4527 a day",
                                      "promo_rules.md > Holidays and promotions", "refused", "403"]


def test_b_4_smoke_reports_failures(client):
    from app.smoke import smoke
    out = smoke(StoreApi("http://testserver", "not-a-key", http=client))
    assert [ok for _, ok, _ in out] == [True, False, False, False, False, True]
    assert out[1][2] == "error 403: API key not valid."


# ---------- Challenge 1: definition of done ----------

def test_done_d3_no_secrets():
    from scripts.check_done import secret_problems
    assert secret_problems() == []


def test_done_d4_answers():
    from scripts.check_done import answer_problems
    assert answer_problems() == []


def test_done_d5_associations():
    from scripts.check_done import association_problems
    assert association_problems() == []


def test_done_d6_cost_sheet():
    from scripts.check_done import cost_problems
    assert cost_problems() == []


def test_done_d7_instructions():
    from scripts.check_done import instruction_problems
    assert instruction_problems() == []


def test_done_d8_readme():
    from scripts.check_done import readme_problems
    assert readme_problems() == []
