"""Day 10 capstone: the screens call the API. The client's acceptance tests. Do not change."""
from pathlib import Path

import pytest

from app.api_client import ApiError, StoreApi, reply_text

TEST_KEY = "test-key-1"


@pytest.fixture
def api(client):
    """A StoreApi that talks to the API inside this process."""
    return StoreApi("http://testserver", TEST_KEY, http=client)


def test_u1_kpis_through_the_api(api):
    out = api.kpis(1)
    assert (out["sales_per_day"], out["store_days"], out["change_vs_last_year"]) == (4527, 175, -1.1)
    assert api.kpis(1, "2015-07-01", "2015-07-31")["store_days"] == 27


def test_u1_unknown_store_raises(api):
    with pytest.raises(ApiError) as err:
        api.kpis(7)
    assert (err.value.status, err.value.detail) == (404, "Store 7 not found")


def test_u2_ask_through_the_api(api):
    out = api.ask("Can I put on a promotion on a bank holiday?")
    assert out["sources"] == ["promo_rules.md > Holidays and promotions"]


def test_u2_wrong_key_raises_403(client):
    with pytest.raises(ApiError) as err:
        StoreApi("http://testserver", "wrong", http=client).ask("Can I put on a promotion on a bank holiday?")
    assert err.value.status == 403


def test_u3_answer_with_sources(api):
    text = reply_text(api, "Can I put on a promotion on a bank holiday?")
    assert text.startswith("No, not unless the regional manager approves it in writing")
    assert text.endswith("\n\nSources: promo_rules.md > Holidays and promotions")


def test_u3_refusal_has_no_sources_line(api):
    assert "Sources:" not in reply_text(api, "What is the store manager's salary?")


def test_u3_api_not_running():
    down = StoreApi("http://127.0.0.1:9", TEST_KEY)
    assert reply_text(down, "Can I put on a promotion on a bank holiday?") == (
        "The store API is not running. Start it with: python -m uvicorn app.api:app")


@pytest.mark.parametrize("status, detail, expected", [
    (401, "Missing API key. Send it in the X-API-Key header.", "The chat has no valid API key. Check STORE_API_KEY in .env."),
    (403, "API key not valid.", "The chat has no valid API key. Check STORE_API_KEY in .env."),
    (429, "Too many calls. Try again in 42 seconds.", "Too many questions in a minute. Too many calls. Try again in 42 seconds."),
    (422, "whatever", "Please type a question of 3 to 500 characters."),
    (500, "boom", "Sorry, the store API failed. Please ask again."),
])
def test_u3_errors_in_plain_words(monkeypatch, status, detail, expected):
    api = StoreApi("http://x", TEST_KEY)

    def fail(question):
        raise ApiError(status, detail)
    monkeypatch.setattr(api, "ask", fail)
    assert reply_text(api, "anything") == expected


def test_u4_chat_window_uses_only_the_api():
    code = Path("app/chat.py").read_text(encoding="utf-8")
    assert "reply_text(" in code, "app/chat.py must get its answers with reply_text()"
    assert "answer_question(" not in code, "app/chat.py still calls the assistant code directly"
    assert "from app.answer" not in code and "load_kept" not in code
