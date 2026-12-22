"""Day 19: acceptance tests for rag/advanced.py, prompts/rewrite.md and prompts/followup.md. Given: do not edit.

Run one step:   python -m pytest -q tests/test_day19_advanced.py -k a1
"""
import json
from pathlib import Path

import pytest

from rag import advanced as adv
from rag.store import build_store, retrieve

CHUNKS = Path("data/chunks/chunks.jsonl")
Q25 = "Should we cut our prices when a competitor opens nearby?"
Q18 = "How many extra cashiers do we need on promo days?"


@pytest.fixture(scope="module")
def chunks():
    if not CHUNKS.exists():
        pytest.skip("Run python -m scripts.ingest first (Day 17)")
    return [json.loads(l) for l in CHUNKS.read_text(encoding="utf-8").splitlines() if l.strip()]


@pytest.fixture(scope="module")
def store(chunks):
    return build_store(chunks)


@pytest.fixture(scope="module")
def df():
    from src.dashboard_data import load_kept
    return load_kept()


def c(cid, section="s", text="t", source="f.md", page=None, version=None, score=0.0):
    return {"id": cid, "source": source, "section": section, "text": text, "page": page, "version": version,
            "cite": f"{source} > {section}", "doc_type": "sop", "row": None, "score": score}


# ---- A1 rewrite ----
def test_a1_three_versions_in_document_words():
    v = adv.rewrite(Q25)
    assert len(v) == 3 and Q25 not in v
    assert any("price war" in x for x in v), "the word list is not reaching the model"


def test_a1_keeps_store_and_month():
    v = adv.rewrite("What were store 262 sales in July 2015?")
    assert v and all("262" in x and "July 2015" in x for x in v[:1])


def test_a1_cleans_numbering():
    tpl = "Write 3 versions.\nKeep every store number.\n{glossary}\nQuestion: {question}"
    out = adv.rewrite(Q25, 3, template=tpl)
    assert all(not x[:2].strip().rstrip(".").isdigit() for x in out)
    assert len(out) == len(set(out))


# ---- A2 fuse ----
def test_a2_rank_fusion_points():
    a, b = c("a"), c("b")
    out = adv.fuse([[a, b], [b]])
    assert [x["id"] for x in out] == ["b", "a"]
    assert out[0]["fused"] == round(1 / 62 + 1 / 61, 4) and out[1]["fused"] == round(1 / 61, 4)


def test_a2_no_duplicates_and_empty():
    out = adv.fuse([[c("a")], [c("a")], []])
    assert len(out) == 1
    assert adv.fuse([]) == []


# ---- A3 multi_query ----
def test_a3_multi_query_widens_the_net(store):
    found = adv.multi_query(Q25, store, depth=10)
    assert found["versions"][0] == Q25 and len(found["versions"]) == 4
    ids = [x["id"] for x in found["pool"]]
    assert "sop_competition_reporting_v6.1.txt#2" in ids
    assert "sop_competition_reporting_v6.1.txt#2" not in [x["id"] for x in retrieve(store, Q25, 10)]
    assert len(ids) == len(set(ids))


# ---- B1 keyword_score ----
def test_b1_keyword_share():
    ch = c("x", section="5. Staff planning", text="roster one extra cashier for every 400 expected customers")
    assert adv.keyword_score("extra cashiers on promo days", ch) == round(2 / 4, 3)
    assert adv.keyword_score("the", ch) == 0.0


# ---- B2 hybrid ----
def test_b2_hybrid_mixes_and_sorts(store):
    out = adv.hybrid(store, Q18, k=3, w=0.5)
    assert len(out) == 3 and out[0]["id"] == "sop_store_operations_v4.2.txt#6"
    assert all(out[i]["hybrid"] >= out[i + 1]["hybrid"] for i in range(2))


def test_b2_weight_one_is_keyword_only(store):
    out = adv.hybrid(store, Q18, k=1, w=1.0)
    assert out[0]["hybrid"] == adv.keyword_score(Q18, out[0])


# ---- B3 rerank ----
def test_b3_rerank_uses_every_version():
    a = c("a", text="price war rules")
    b = c("b", text="competitor nearby report")
    out = adv.rerank(["competitor?", "start a price war?"], [b, a], keep=2)
    assert [x["id"] for x in out] == ["a", "b"] and out[0]["rerank"] == 2


def test_b3_ties_keep_the_earlier_rank():
    a, b = c("a", text="x y"), c("b", text="x y")
    assert [x["id"] for x in adv.rerank(["x y"], [b, a], keep=2)] == ["b", "a"]


def test_b3_keep(store):
    pool = adv.multi_query(Q18, store)["pool"]
    out = adv.rerank([Q18], pool, keep=3)
    assert len(out) == 3 and out[0]["id"] == "sop_store_operations_v4.2.txt#6"


# ---- C1 expand_parents ----
def test_c1_joins_a_split_section(chunks):
    child = next(x for x in chunks if x["id"] == "sop_store_operations_v4.2.txt#3")
    out = adv.expand_parents([child], chunks)
    assert len(out) == 1 and "08:00 to 20:00" in out[0]["text"] and "railway" in out[0]["text"]
    assert out[0]["cite"] == "sop_store_operations_v4.2.txt p.1-2 > 2. Opening hours (version 4.2)"
    assert out[0]["section"] == "2. Opening hours"


def test_c1_one_parent_per_section_and_cap(chunks):
    two = [x for x in chunks if x["section"] == "2. Opening hours"]
    other = [x for x in chunks if x["id"] in ("promo_rules_2015.md#1", "promo_rules_2015.md#2")]
    out = adv.expand_parents(two + other, chunks, max_parents=2)
    assert len(out) == 2 and out[1]["id"] == "promo_rules_2015.md#1"


def test_c1_single_chunk_unchanged(chunks):
    one = next(x for x in chunks if x["id"] == "promo_rules_2015.md#1")
    assert adv.expand_parents([one], chunks)[0]["cite"] == one["cite"]


# ---- C2 search_v2 ----
def test_c2_beats_day18_on_the_three_misses(store):
    for q, want in [(Q18, "5. Staff planning"), ("What are the normal opening hours of a store?", "2. Opening hours")]:
        assert adv.search_v2(q, store, k=3)[0]["section"] == want


def test_c2_parents_option(store):
    out = adv.search_v2("What are the normal opening hours of a store?", store, k=3, parents=2)
    assert len(out) <= 2 and "railway" in out[0]["text"]


def test_c2_target_met(store):
    from rag.measure19 import top1
    before = top1(lambda q: retrieve(store, q, 10))
    after = top1(lambda q: adv.search_v2(q, store, 10))
    assert after["score"] >= before["score"] * 1.15


# ---- D1 standalone ----
def test_d1_first_turn_unchanged():
    assert adv.standalone("What were store 262 sales in July 2015?", []) == "What were store 262 sales in July 2015?"


def test_d1_short_follow_up_takes_store_and_year():
    h = ["What were store 262 sales in July 2015?"]
    assert adv.standalone("And in June?", h) == "What were store 262 sales in June 2015?"


def test_d1_new_store_keeps_month():
    h = ["How many customers per day did store 1 have in June 2015?"]
    assert adv.standalone("What about store 512?", h) == "How many customers per day did store 512 have in June 2015?"


def test_d1_new_topic_gets_store_and_month():
    h = ["What were store 262 sales in July 2015?", "What were store 262 sales in June 2015?"]
    out = adv.standalone("Was the promo uplift better then?", h)
    assert "store 262" in out and "June 2015" in out and "uplift" in out


def test_d1_end_to_end_chat(store, df):
    h, r = [], None
    for m in ["What were store 262 sales in July 2015?", "And in June?"]:
        r = adv.answer_v2(m, store, df, history=h)
        h.append(r["asked"])
    assert r["route"] == "sales + documents" and "20347" in r["parsed"].answer
