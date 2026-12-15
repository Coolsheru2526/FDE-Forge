"""Day 17, Challenge B: the client's acceptance tests for chunks and citations. Do not change."""
from rag.chunking import chunk_by_sentence, chunk_fixed, cite, rules_cut
from rag.loaders import load_all
from rag.measure import load_key_rules

DOC = {"text": "", "source": "x.md", "doc_type": "rules", "section": "S", "page": None, "row": None, "version": None}


def test_b1_cite_every_shape():
    assert cite({**DOC, "source": "promo_rules_2015.md", "section": "Daily Promo", "version": "2015"}) == \
        "promo_rules_2015.md > Daily Promo (version 2015)"
    assert cite({**DOC, "source": "sop_store_operations_v4.2.txt", "page": 2, "section": "2. Opening hours",
                 "version": "4.2"}) == "sop_store_operations_v4.2.txt p.2 > 2. Opening hours (version 4.2)"
    assert cite({**DOC, "source": "data_dictionary.csv", "row": 5, "section": "Sales"}) == "data_dictionary.csv row 5 > Sales"


def test_b2_fixed_windows_cross_sections_but_not_files():
    docs = [{**DOC, "section": "A", "text": "one two three"}, {**DOC, "section": "B", "text": "four five six"},
            {**DOC, "source": "y.md", "section": "C", "text": "seven eight"}]
    chunks = chunk_fixed(docs, size=4, overlap=1)
    assert [c["text"] for c in chunks] == ["one two three four", "four five six", "seven eight"]
    assert [c["section"] for c in chunks] == ["A", "B", "C"]
    assert [c["id"] for c in chunks] == ["x.md#1", "x.md#2", "y.md#1"]
    assert chunks[0]["cite"] == "x.md > A"


def test_b2_fixed_on_client_documents():
    assert len(chunk_fixed(load_all())) == 41


def test_b3_sentences_never_cut():
    doc = {**DOC, "text": "Aa bb cc. Dd ee ff gg. Hh ii."}
    assert [c["text"] for c in chunk_by_sentence([doc], max_words=6)] == ["Aa bb cc.", "Dd ee ff gg. Hh ii."]
    assert [c["text"] for c in chunk_by_sentence([doc], max_words=2)] == ["Aa bb cc.", "Dd ee ff gg.", "Hh ii."]


def test_b3_chunks_never_mix_documents():
    docs = [{**DOC, "section": "A", "text": "One. Two."}, {**DOC, "section": "B", "text": "Three."}]
    chunks = chunk_by_sentence(docs, max_words=60)
    assert [(c["section"], c["text"]) for c in chunks] == [("A", "One. Two."), ("B", "Three.")]


def test_b3_sentence_on_client_documents():
    chunks = chunk_by_sentence(load_all())
    assert len(chunks) == 44
    assert all(len(c["text"].split()) <= 60 for c in chunks)


def test_b4_rules_cut():
    chunks = [{**DOC, "text": "Stores cannot cancel a Promo day themselves. To move"}]
    rules = ["Stores cannot cancel a Promo day themselves.", "To move a Promo day, ask the regional office."]
    assert rules_cut(chunks, rules) == ["To move a Promo day, ask the regional office."]
    assert rules_cut(chunk_by_sentence(load_all()), load_key_rules()) == []
    assert rules_cut(chunk_fixed(load_all()), load_key_rules()) == [
        "Use at least eight weeks of history before claiming a promotion works."]
