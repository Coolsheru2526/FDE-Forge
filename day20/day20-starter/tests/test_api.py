"""Day 10 Challenges A, B and 2: the API over HTTP. The client's acceptance tests. Do not change.

The client fixture (tests/conftest.py) calls the API inside this process and sends a valid key.
"""
import pandas as pd
import pytest
from pydantic import ValidationError

from app.api_schemas import AskIn, AskOut

KPIS_1 = {"store": 1, "start": "2015-01-01", "end": "2015-07-31", "sales_per_day": 4527,
          "customers_per_day": 531, "sales_per_customer": 8.52, "store_days": 175,
          "change_vs_last_year": -1.1}
Q01 = "Can I put on a promotion on a bank holiday?"


# ---------- Challenge A ----------

def test_a2_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok", "stores": 62, "rows": 48115}


def test_a3_store_kpis(client):
    r = client.get("/store/1/kpis", params={"start": "2015-01-01", "end": "2015-07-31"})
    assert r.status_code == 200
    assert r.json() == KPIS_1


def test_a3_default_dates_are_jan_to_jul_2015(client):
    assert client.get("/store/1/kpis").json() == KPIS_1


def test_a3_store_not_in_data_404(client):
    r = client.get("/store/7/kpis")
    assert r.status_code == 404
    assert r.json() == {"detail": "Store 7 not found"}


def test_a3_both_in_swagger(client):
    paths = client.get("/openapi.json").json()["paths"]
    assert "get" in paths["/health"] and "get" in paths["/store/{store_id}/kpis"]


# ---------- Challenge B ----------

def test_b1_ask_in_fields():
    body = AskIn(question=Q01)
    assert body.question == Q01 and body.store_id is None
    assert AskIn(question=Q01, store_id=1).store_id == 1


def test_b1_ask_out_fields():
    out = AskOut(answer="x", refused=True, sources=[])
    assert out.model_dump() == {"answer": "x", "refused": True, "sources": []}


def test_b1_swagger_shows_descriptions_and_examples():
    for model in (AskIn, AskOut):
        assert model.model_json_schema().get("properties"), f"{model.__name__} has no fields yet"
        for name, prop in model.model_json_schema()["properties"].items():
            assert prop.get("description"), f"{model.__name__}.{name} has no description"
            assert prop.get("examples"), f"{model.__name__}.{name} has no example"


def test_b3_ask(client):
    r = client.post("/ask", json={"question": Q01})
    assert r.status_code == 200
    body = r.json()
    assert body["refused"] is False and body["sources"] == ["promo_rules.md > Holidays and promotions"]


def test_b3_ask_unknown_question_offline(client):
    body = client.post("/ask", json={"question": "hello there"}).json()
    assert body["refused"] is True and body["sources"] == []


def test_b3_get_sales_loads_once():
    from app.api import get_sales
    assert get_sales() is get_sales()


def test_b3_health_gets_data_from_get_sales(client):
    from app.api import app, get_sales
    tiny = pd.DataFrame({"Store": [1, 1, 2], "Sales": [5, 6, 7]})
    app.dependency_overrides[get_sales] = lambda: tiny
    try:
        assert client.get("/health").json() == {"status": "ok", "stores": 2, "rows": 3}
    finally:
        app.dependency_overrides.clear()


# ---------- Challenge 2 ----------

@pytest.mark.parametrize("question", ["  hi  ", "x" * 501, "bad\x00question"])
def test_v1_bad_question_refused(question):
    with pytest.raises(ValidationError):
        AskIn(question=question)


def test_v1_question_is_stripped():
    assert AskIn(question="  " + Q01 + "  ").question == Q01


@pytest.mark.parametrize("store_id", [0, 1116])
def test_v1_store_id_range(store_id):
    with pytest.raises(ValidationError):
        AskIn(question=Q01, store_id=store_id)


def test_v1_misspelt_field_is_an_error(client):
    r = client.post("/ask", json={"qustion": Q01})
    assert r.status_code == 422
    r = client.post("/ask", json={"question": Q01, "store": 1})
    assert r.status_code == 422


@pytest.mark.parametrize("store_id", [0, 1116])
def test_v2_store_id_out_of_range_422(client, store_id):
    assert client.get(f"/store/{store_id}/kpis").status_code == 422


def test_v2_dates_reversed_422(client):
    r = client.get("/store/1/kpis", params={"start": "2015-07-31", "end": "2015-01-01"})
    assert r.status_code == 422
    assert r.json() == {"detail": "end must be on or after start"}


def test_v2_dates_outside_data_422(client):
    r = client.get("/store/1/kpis", params={"start": "2015-01-01", "end": "2015-08-31"})
    assert r.status_code == 422
    assert r.json() == {"detail": "dates must be between 2013-01-01 and 2015-07-31"}


def test_v2_store_not_in_data_still_404(client):
    r = client.get("/store/7/kpis")
    assert r.status_code == 404 and r.json() == {"detail": "Store 7 not found"}
