"""Day 18, Challenge A: acceptance tests for rag/store.py. Given: do not edit."""
import json
from pathlib import Path

import numpy as np
import pytest

from app.retrieve import embed
from rag.store import (
    build_store,
    load_store,
    replace_family,
    retrieve,
    save_store,
    search_text,
)

CHUNKS = Path("data/chunks/chunks.jsonl")


def chunk(source, section, text, doc_type="rules", version=None, n=1):
    cite = f"{source} > {section}" + (f" (version {version})" if version else "")
    return {"text": text, "source": source, "doc_type": doc_type, "section": section, "page": None,
            "row": None, "version": version, "id": f"{source}#{n}", "cite": cite}


@pytest.fixture
def small():
    return [
        chunk("promo_rules_2015.md", "Daily Promo", "Stores cannot cancel a Promo day themselves.", version="2015"),
        chunk("sop_store_operations_v4.2.txt", "7. Cash handling", "Tills are counted at closing by two staff members.",
              doc_type="sop", version="4.2"),
        chunk("sop_store_operations_v4.2.txt", "2. Opening hours", "Stores open from 08:00 to 20:00.",
              doc_type="sop", version="4.2", n=2),
        chunk("data_dictionary.csv", "Sales", "Column Sales: The turnover of a store on one day.", doc_type="dictionary"),
    ]


@pytest.fixture(scope="module")
def real():
    if not CHUNKS.exists():
        pytest.skip("Run python -m scripts.ingest first (Day 17)")
    return [json.loads(line) for line in CHUNKS.read_text(encoding="utf-8").splitlines() if line.strip()]


# ---- A1 build ----
def test_a1_one_row_per_chunk_in_order(small):
    store = build_store(small)
    assert store["vectors"].shape == (4, 256)
    assert [c["id"] for c in store["chunks"]] == [c["id"] for c in small]
    assert np.allclose(store["vectors"][1], embed([search_text(small[1])])[0])


def test_a1_does_not_change_the_chunks_given(small):
    before = json.dumps(small)
    store = build_store(small)
    store["chunks"][0]["text"] = "changed"
    assert json.dumps(small) == before


# ---- A2 save and load ----
def test_a2_save_then_load_gives_the_same_store(small, tmp_path):
    store = build_store(small)
    save_store(store, tmp_path)
    again = load_store(tmp_path)
    assert again["chunks"] == store["chunks"]
    assert np.array_equal(again["vectors"], store["vectors"])


def test_a2_load_refuses_a_broken_store(small, tmp_path):
    store = build_store(small)
    save_store(store, tmp_path)
    lines = (tmp_path / "chunks.jsonl").read_text(encoding="utf-8").splitlines()
    (tmp_path / "chunks.jsonl").write_text("\n".join(lines[:-1]) + "\n", encoding="utf-8")
    with pytest.raises(ValueError):
        load_store(tmp_path)


# ---- A3 retrieve ----
def test_a3_best_first_with_scores(real):
    top = retrieve(build_store(real), "Can a store cancel a promo day?", 3)
    assert [c["cite"] for c in top] == [
        "promo_rules_2015.md > Daily Promo (version 2015)",
        "kpi_definitions.md > Promo day uplift (version 3)",
        "data_dictionary.csv row 8 > Promo",
    ]
    assert [c["score"] for c in top] == [0.674, 0.622, 0.514]


def test_a3_filter_by_doc_type(real):
    top = retrieve(build_store(real), "Can a store cancel a promo day?", 3, doc_types=["sop", "email"])
    assert top and all(c["doc_type"] in ("sop", "email") for c in top)
    assert top[0]["cite"] == "email_regional_office.txt > Christmas trading 2015 (from Store manager, store 262, 2015-05-28)"


def test_a3_results_are_copies(real):
    store = build_store(real)
    top = retrieve(store, "Who counts the tills?", 1)
    top[0]["text"] = "changed"
    assert "score" not in store["chunks"][0] and all(c["text"] != "changed" for c in store["chunks"])


def test_a3_edge_cases(small):
    store = build_store(small)
    assert len(retrieve(store, "tills", 10)) == 4
    assert retrieve(store, "tills", 0) == []
    assert retrieve(store, "tills", 3, doc_types=["email"]) == []


# ---- A4 replace a document family ----
def test_a4_new_version_replaces_the_old_one(small):
    store = build_store(small)
    new = [chunk("sop_store_operations_v4.3.txt", "7. Cash handling", "Differences above 10 euros are reported.",
                 doc_type="sop", version="4.3")]
    store2, removed = replace_family(store, new)
    assert removed == ["sop_store_operations_v4.2.txt"]
    assert [c["source"] for c in store2["chunks"]] == ["promo_rules_2015.md", "data_dictionary.csv",
                                                       "sop_store_operations_v4.3.txt"]
    assert store2["vectors"].shape == (3, 256)
    assert np.allclose(store2["vectors"][0], store["vectors"][0])
    assert retrieve(store2, "till differences euros", 1)[0]["source"] == "sop_store_operations_v4.3.txt"


def test_a4_an_older_version_is_refused_and_nothing_changes(small):
    store = build_store(small)
    old = [chunk("sop_store_operations_v4.1.txt", "7. Cash handling", "Old text.", doc_type="sop", version="4.1")]
    with pytest.raises(ValueError):
        replace_family(store, old)
    assert len(store["chunks"]) == 4


def test_a4_a_new_family_is_just_added(small):
    store = build_store(small)
    store2, removed = replace_family(store, [chunk("faq_2015.md", "Returns", "Returns within 14 days.")])
    assert removed == [] and len(store2["chunks"]) == 5
