"""Day 9 acceptance tests: the feedback log (f1-f3, challenge). Do not change."""
import json

import pandas as pd
import pytest

from app import feedback as fb


def test_f1_log_appends_lines(tmp_path):
    path = tmp_path / "sub" / "feedback.jsonl"
    rec = fb.log_feedback("Q one?", "A one.", "up", path)
    fb.log_feedback("Q two?", "A two.", "down", path)
    assert list(rec) == ["time", "question", "answer", "rating"] and len(rec["time"]) == 19
    lines = path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2
    assert json.loads(lines[1])["rating"] == "down" and json.loads(lines[0])["question"] == "Q one?"


def test_f1_bad_rating_refused(tmp_path):
    path = tmp_path / "feedback.jsonl"
    with pytest.raises(ValueError):
        fb.log_feedback("Q?", "A.", "maybe", path)
    assert not path.exists()


def test_f2_load_missing_file_is_empty(tmp_path):
    table = fb.load_feedback(tmp_path / "none.jsonl")
    assert len(table) == 0 and list(table.columns) == fb.COLUMNS


def test_f2_load_skips_blank_lines(tmp_path):
    path = tmp_path / "feedback.jsonl"
    fb.log_feedback("Q?", "A.", "up", path)
    with path.open("a", encoding="utf-8") as f:
        f.write("\n")
    fb.log_feedback("Q2?", "A2.", "down", path)
    table = fb.load_feedback(path)
    assert list(table["rating"]) == ["up", "down"] and list(table.columns) == fb.COLUMNS


def test_f3_summary():
    table = pd.DataFrame({"time": ["t"] * 3, "question": ["q"] * 3, "answer": ["a"] * 3, "rating": ["up", "down", "up"]})
    assert fb.feedback_summary(table) == {"Answers rated": 3, "Helpful": 2, "Not helpful": 1, "Helpful %": 67}


def test_f3_summary_empty():
    assert fb.feedback_summary(pd.DataFrame(columns=fb.COLUMNS))["Helpful %"] is None
