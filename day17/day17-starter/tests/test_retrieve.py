"""Challenge B: tests for app/retrieve.py (the Day 5 search), which no test ran before."""
import numpy as np

from app.retrieve import _stem, _windows, embed, load_chunks, top_chunks


def test_stem_cuts_endings_but_keeps_short_words():
    assert _stem("promotions") == "promotion"
    assert _stem("opening") == "open"
    assert _stem("bus") == "bus"


def test_windows_overlap():
    assert _windows(list("abcdefghij"), 4, 1) == [list("abcd"), list("defg"), list("ghij")]


def test_embed_rows_have_length_one_or_zero():
    vectors = embed(["", "sales sales", "the and of"])
    assert vectors.shape == (3, 256)
    assert np.allclose(np.linalg.norm(vectors, axis=1), [0.0, 1.0, 0.0])


def test_load_chunks_count_and_label():
    chunks = load_chunks()
    assert len(chunks) == 40
    assert chunks[0]["label"] == "data_dictionary.md > Store"
    assert chunks[0]["text"].startswith("Data Dictionary: Rossmann sales data > Store: ")


def test_top_chunks_sunday_question():
    best = top_chunks("Can I open on Sunday?")
    assert [b["label"] for b in best] == ["sop_store_operations.md > Opening hours",
                                          "data_dictionary.md > Open",
                                          "sop_competition_and_reporting.md > New competitor nearby"]
    assert best[0]["score"] == 0.472


def test_title_only_file_makes_no_chunk(tmp_path, monkeypatch):
    import app.retrieve as retrieve
    (tmp_path / "a_empty.md").write_text("# Only a title\n")
    (tmp_path / "b_rules.md").write_text("# Rules\n## Hours\nOpen at eight.\n")
    monkeypatch.setattr(retrieve, "DOCS", tmp_path)
    assert retrieve.load_chunks() == [{"label": "b_rules.md > Hours", "text": "Rules > Hours: Open at eight."}]
