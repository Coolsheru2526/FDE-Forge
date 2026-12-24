"""Day 10 Challenges 1 and 3: API keys and rate limits. The client's acceptance tests. Do not change."""
import pytest
from fastapi import HTTPException

from app.api_security import RateLimiter, require_api_key

TEST_KEY = "test-key-1"


class FakeClock:
    """A clock the test moves by hand."""
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


# ---------- Challenge 1 ----------

def test_k1_missing_key_401(api_env):
    for key in (None, ""):
        with pytest.raises(HTTPException) as err:
            require_api_key(key)
        assert err.value.status_code == 401
        assert err.value.detail == "Missing API key. Send it in the X-API-Key header."


def test_k1_wrong_key_403_and_not_echoed(api_env):
    with pytest.raises(HTTPException) as err:
        require_api_key("my-secret-guess-123")
    assert err.value.status_code == 403
    assert err.value.detail == "API key not valid."
    assert "my-secret-guess-123" not in str(err.value.detail)


def test_k1_good_keys_pass(api_env):
    assert require_api_key(TEST_KEY) == TEST_KEY
    assert require_api_key("test-key-2") == "test-key-2"


def test_k2_kpis_and_ask_need_a_key(anon):
    assert anon.get("/store/1/kpis").status_code == 401
    assert anon.post("/ask", json={"question": "Can I put on a promotion on a bank holiday?"}).status_code == 401
    assert anon.get("/store/1/kpis", headers={"X-API-Key": "wrong"}).status_code == 403


def test_k2_health_stays_open(anon):
    assert anon.get("/health").status_code == 200


def test_k2_swagger_shows_the_lock(anon):
    spec = anon.get("/openapi.json").json()
    assert "APIKeyHeader" in spec["components"]["securitySchemes"]
    assert spec["paths"]["/store/{store_id}/kpis"]["get"].get("security")
    assert spec["paths"]["/ask"]["post"].get("security")
    assert not spec["paths"]["/health"]["get"].get("security")


# ---------- Challenge 3 ----------

def test_r1_allows_up_to_the_limit():
    clock = FakeClock()
    lim = RateLimiter(limit=3, window_seconds=60, clock=clock)
    assert [lim.allow("k") for _ in range(3)] == [(True, 0)] * 3
    assert lim.allow("k") == (False, 60)


def test_r1_window_slides():
    clock = FakeClock()
    lim = RateLimiter(limit=3, window_seconds=60, clock=clock)
    for t in (0, 1, 2):
        clock.now = t
        assert lim.allow("k") == (True, 0)
    clock.now = 30
    assert lim.allow("k") == (False, 30)
    clock.now = 60  # the call at 0 is now exactly 60 s old: it no longer counts
    assert lim.allow("k") == (True, 0)
    assert lim.allow("k") == (False, 1)


def test_r1_refused_calls_are_not_counted():
    clock = FakeClock()
    lim = RateLimiter(limit=1, window_seconds=60, clock=clock)
    assert lim.allow("k") == (True, 0)
    for t in (10, 20, 59.5):
        clock.now = t
        assert lim.allow("k")[0] is False
    clock.now = 60
    assert lim.allow("k") == (True, 0)


def test_r1_retry_after_rounds_up():
    clock = FakeClock()
    lim = RateLimiter(limit=1, window_seconds=60, clock=clock)
    lim.allow("k")
    clock.now = 0.5
    assert lim.allow("k") == (False, 60)


def test_r1_each_key_has_its_own_count():
    lim = RateLimiter(limit=1, window_seconds=60, clock=FakeClock())
    assert lim.allow("a") == (True, 0)
    assert lim.allow("b") == (True, 0)
    assert lim.allow("a")[0] is False


def test_r2_eleventh_call_in_a_minute_429(client):
    codes = [client.get("/store/1/kpis").status_code for _ in range(10)]
    assert codes == [200] * 10
    r = client.get("/store/1/kpis")
    assert r.status_code == 429
    assert r.json()["detail"].startswith("Too many calls. Try again in ")
    assert r.json()["detail"] == f"Too many calls. Try again in {r.headers['Retry-After']} seconds."


def test_r2_limit_is_per_key(client):
    for _ in range(10):
        client.get("/store/1/kpis")
    assert client.get("/store/1/kpis", headers={"X-API-Key": "test-key-2"}).status_code == 200


def test_r2_health_is_not_limited(client):
    assert {client.get("/health").status_code for _ in range(15)} == {200}
