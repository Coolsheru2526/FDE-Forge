"""Day 17, Challenge C: the client's acceptance tests for old rule versions. Do not change."""
from rag.loaders import load_all
from rag.versions import changed_sections, drop_superseded

DOC = {"text": "t", "doc_type": "rules", "section": "S", "page": None, "row": None}


def test_c1_client_documents_drop_the_2014_rules():
    docs = load_all()
    kept, dropped = drop_superseded(docs)
    assert dropped == ["promo_rules_2014.md"]
    assert len(kept) == 39
    assert [d for d in docs if d["source"] != "promo_rules_2014.md"] == kept


def test_c1_compares_versions_as_numbers():
    docs = [{**DOC, "source": "sop_a_v4.2.txt", "version": "4.2"}, {**DOC, "source": "sop_a_v4.10.txt", "version": "4.10"},
            {**DOC, "source": "notes.md", "version": None}]
    kept, dropped = drop_superseded(docs)
    assert [d["source"] for d in kept] == ["sop_a_v4.10.txt", "notes.md"]
    assert dropped == ["sop_a_v4.2.txt"]


def test_c2_what_changed_in_2015():
    changes = changed_sections(load_all(), "promo_rules_2014.md", "promo_rules_2015.md")
    assert [c["section"] for c in changes] == ["Daily Promo", "Promo2", "Combining promotions",
                                               "Holidays and promotions", "Measuring promotion impact"]
    assert "cancel a Promo day by telling the regional office one day ahead" in changes[0]["old"]


def test_c2_gone_and_new_sections():
    docs = [{**DOC, "source": "old.md", "section": "A", "text": "same"}, {**DOC, "source": "old.md", "section": "B", "text": "x"},
            {**DOC, "source": "new.md", "section": "A", "text": "same"}, {**DOC, "source": "new.md", "section": "C", "text": "y"}]
    assert changed_sections(docs, "old.md", "new.md") == [
        {"section": "B", "old": "x", "new": None}, {"section": "C", "old": None, "new": "y"}]
