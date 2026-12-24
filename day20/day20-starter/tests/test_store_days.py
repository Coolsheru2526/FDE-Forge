"""Tests for GET /store/{store_id}/days. Reviewed: each test fails when its rule is broken.

The client and anon fixtures are in tests/conftest.py (Day 10): client sends a valid key, anon sends none.
Store 1, 1 to 7 July 2015: 6 open days (5 July is a Sunday, closed), promo on 1, 2 and 3 July.
"""

WEEK = {"start": "2015-07-01", "end": "2015-07-07"}


def test_one_week_lists_open_days_only(client):
    r = client.get("/store/1/days", params=WEEK)
    assert r.status_code == 200
    body = r.json()
    assert body["count"] == 6
    dates = [d["date"] for d in body["days"]]
    assert dates == ["2015-07-01", "2015-07-02", "2015-07-03", "2015-07-04", "2015-07-06", "2015-07-07"]
    assert body["days"][0] == {"date": "2015-07-01", "sales": 5223, "customers": 562, "promo": 1}


def test_last_day_is_included(client):
    body = client.get("/store/1/days", params={"start": "2015-07-07", "end": "2015-07-07"}).json()
    assert [d["date"] for d in body["days"]] == ["2015-07-07"]


def test_promo_one_gives_promo_days_only(client):
    body = client.get("/store/1/days", params={**WEEK, "promo": 1}).json()
    assert body["count"] == 3
    assert {d["promo"] for d in body["days"]} == {1}


def test_promo_zero_gives_no_promo_days_only(client):
    body = client.get("/store/1/days", params={**WEEK, "promo": 0}).json()
    assert body["count"] == 3
    assert {d["promo"] for d in body["days"]} == {0}


def test_promo_two_is_refused(client):
    assert client.get("/store/1/days", params={**WEEK, "promo": 2}).status_code == 422


def test_no_key_401(anon):
    assert anon.get("/store/1/days", params=WEEK).status_code == 401


def test_store_not_in_data_404(client):
    r = client.get("/store/7/days", params=WEEK)
    assert r.status_code == 404
    assert r.json() == {"detail": "Store 7 not found"}


def test_dates_in_wrong_order_422(client):
    r = client.get("/store/1/days", params={"start": "2015-07-07", "end": "2015-07-01"})
    assert r.status_code == 422


def test_31_days_allowed_32_refused(client):
    ok = client.get("/store/1/days", params={"start": "2015-07-01", "end": "2015-07-31"})
    too_long = client.get("/store/1/days", params={"start": "2015-06-30", "end": "2015-07-31"})
    assert ok.status_code == 200 and ok.json()["count"] == 27
    assert too_long.status_code == 422


def test_dates_outside_the_data_422(client):
    r = client.get("/store/1/days", params={"start": "2012-12-25", "end": "2013-01-05"})
    assert r.status_code == 422
