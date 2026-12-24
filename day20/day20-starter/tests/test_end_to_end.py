"""Day 12, A4: end-to-end tests. One question goes through the whole flow:
key check -> rate limit -> input check -> search -> gate -> prompt + model (replay) -> source check -> reply.
"""
Q01 = "Can I put on a promotion on a bank holiday?"
O3 = "What is Rossmann's share price today?"
Q24 = "What does a blank CompetitionDistance mean?"


def test_answerable_question_has_a_source(client):
    body = client.post("/ask/trace", json={"question": Q01}).json()
    assert body["refused"] is False
    assert body["sources"] == ["promo_rules.md > Holidays and promotions"]
    assert body["model_called"] is True


def test_out_of_scope_refused_before_the_model(client):
    body = client.post("/ask/trace", json={"question": O3}).json()
    assert body == {"answer": "I can't answer that from the store documents.", "refused": True,
                    "sources": [], "top_score": 0.187, "paragraphs": body["paragraphs"],
                    "model_called": False}


def test_answer_without_source_is_refused(client):
    body = client.post("/ask", json={"question": Q24}).json()
    assert body == {"answer": "I can't answer that from the store documents.", "refused": True, "sources": []}


def test_no_key_never_reaches_search(anon):
    r = anon.post("/ask/trace", json={"question": Q01})
    assert r.status_code == 401
