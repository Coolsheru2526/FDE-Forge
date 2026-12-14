"""Guided lab B acceptance tests: input checks and safe file names. Do not edit."""
import pytest
from pydantic import ValidationError

from app.validate_input import RESULTS_DIR, QuestionIn, safe_output_path


def test_b3_valid_question_is_stripped():
    q = QuestionIn(question="  Can I open on a Sunday?  ", store_id=262)
    assert q.question == "Can I open on a Sunday?"
    assert q.store_id == 262


def test_b3_too_short():
    with pytest.raises(ValidationError):
        QuestionIn(question="  hi  ")


def test_b3_too_long():
    with pytest.raises(ValidationError):
        QuestionIn(question="a" * 501)


def test_b3_control_character():
    with pytest.raises(ValidationError):
        QuestionIn(question="Sales for store 7\x00 please")


@pytest.mark.parametrize("store_id", [0, 1116, -5])
def test_b3_store_id_range(store_id):
    with pytest.raises(ValidationError):
        QuestionIn(question="Sales for this store?", store_id=store_id)


def test_b4_safe_name():
    assert safe_output_path("answers_q1.json") == RESULTS_DIR / "answers_q1.json"


@pytest.mark.parametrize("name", ["../../.env", "/etc/passwd", "report.exe", "a b.json", "..json", ""])
def test_b4_unsafe_names(name):
    with pytest.raises(ValueError):
        safe_output_path(name)
