"""Challenge 4: the problems in app/export_answers.py. Do not edit.
These are simple text checks. They prove a line is gone. They do not prove the code is safe."""
from pathlib import Path

SOURCE = (Path(__file__).parent.parent / "app" / "export_answers.py").read_text(encoding="utf-8")


def test_c4_no_eval_of_model_output():
    assert "eval(" not in SOURCE


def test_c4_tls_check_stays_on():
    assert "_create_unverified_context" not in SOURCE
    assert "verify=False" not in SOURCE


def test_c4_no_world_writable_files():
    assert "0o777" not in SOURCE


def test_c4_debug_off_by_default():
    assert "DEBUG = True" not in SOURCE


def test_c4_key_never_printed_or_set():
    assert "API_KEY}" not in SOURCE
    assert 'os.environ["ANTHROPIC_API_KEY"] =' not in SOURCE


def test_c4_output_path_checked():
    assert "safe_output_path(" in SOURCE
    assert 'os.path.join("results", out_name)' not in SOURCE


def test_c4_questions_checked():
    assert "QuestionIn(" in SOURCE
