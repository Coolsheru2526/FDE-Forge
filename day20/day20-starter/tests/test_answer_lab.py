"""Tests for app/answer_lab.py (Guided lab C). Do not edit."""
from app.answer_lab import fill_template, format_chunks, parse_reply

CHUNKS = [
    {"label": "promo_rules.md > Daily Promo", "score": 0.433, "text": "Promotion Rules 2015 > Daily Promo: A store-level Promo runs for a single day."},
    {"label": "data_dictionary.md > Promo", "score": 0.274, "text": "Data Dictionary > Promo: 1 means yes."},
]


def test_c2_format_chunks_lines():
    assert format_chunks(CHUNKS) == (
        "[promo_rules.md > Daily Promo] Promotion Rules 2015 > Daily Promo: A store-level Promo runs for a single day.\n"
        "[data_dictionary.md > Promo] Data Dictionary > Promo: 1 means yes."
    )


def test_c2_no_score_and_empty():
    assert "0.433" not in format_chunks(CHUNKS)
    assert format_chunks([]) == ""


def test_c3_fill_template_replaces_both():
    out = fill_template("P:\n{chunks}\nQ: {question}", "Who sets promos?", CHUNKS)
    assert out == "P:\n" + format_chunks(CHUNKS) + "\nQ: Who sets promos?"


def test_c3_fill_template_keeps_json_braces():
    template = 'Reply like {"answer": "...", "refused": false}\n{question}'
    assert fill_template(template, "Hi?", CHUNKS) == 'Reply like {"answer": "...", "refused": false}\nHi?'


def test_c4_parse_good_reply():
    a = parse_reply('{"answer": "Yes [x.md > y].", "citations": ["x.md > y"], "refused": false}')
    assert a is not None and a.citations == ["x.md > y"] and a.refused is False


def test_c4_parse_fenced_reply():
    raw = '```json\n{"answer": "No.", "citations": [], "refused": true}\n```'
    a = parse_reply(raw)
    assert a is not None and a.refused is True


def test_c4_broken_contract_is_none():
    assert parse_reply('{"answer": "No.", "citations": []}') is None          # refused is missing
    assert parse_reply('{"answer": "No.", "citations": "x", "refused": false}') is None   # wrong type
    assert parse_reply("Sure! The answer is no.") is None                     # not JSON
    assert parse_reply('Here is the JSON:\n{"answer": "No.", "citations": [], "refused": true}') is None
