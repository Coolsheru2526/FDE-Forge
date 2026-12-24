"""Day 11: the client's definition of done for testing, docs and skills. Do not change.

Each test runs one of the Day 11 check scripts. Run a script on its own to see the details:
  python -m scripts.check_tests validate | days      python -m scripts.check_locked
  python -m scripts.check_docs                       python -m scripts.check_skills
"""
from pathlib import Path

from scripts import check_docs, check_locked, check_skills, check_tests

WORKFLOW = Path(".github/workflows/tests.yml")


def workflow_text() -> str:
    assert WORKFLOW.exists(), f"{WORKFLOW} does not exist yet"
    return WORKFLOW.read_text(encoding="utf-8")


# ---------- Challenge A: tests for the validation layer ----------

def test_a_validate_tests_catch_all_planted_bugs():
    caught, planted, lines = check_tests.check("validate")
    assert caught == planted, "\n".join(lines)


# ---------- Challenge B: coverage gate and locked files ----------

def test_b_locked_files_unchanged():
    total, bad = check_locked.changed_files()
    assert not bad, f"Locked files changed: {bad}. Undo with git restore."


def test_b_workflow_runs_on_push_and_pull_request():
    text = workflow_text()
    assert "push" in text and "pull_request" in text


def test_b_workflow_sets_up_python_and_installs():
    text = workflow_text()
    assert "actions/checkout" in text and "actions/setup-python" in text
    assert "pip install -r requirements.txt" in text


def test_b_workflow_has_coverage_gate_of_70():
    text = workflow_text()
    assert "pytest" in text and "--cov" in text and "--cov-fail-under=70" in text


def test_b_workflow_checks_locked_files():
    assert "scripts.check_locked" in workflow_text()


# ---------- Challenge 1: tests for the API layer ----------

def test_ch1_days_tests_catch_all_planted_bugs():
    caught, planted, lines = check_tests.check("days")
    assert caught == planted, "\n".join(lines)


# ---------- Challenge C: docs checked against the code ----------

def test_c_every_function_has_a_docstring():
    assert check_docs.missing_docstrings() == []


def test_c_data_dictionary_matches_the_data():
    from src.dashboard_data import load_kept
    assert check_docs.dictionary_problems(load_kept()) == []


def test_c_readme_paths_and_commands_exist():
    assert check_docs.readme_problems() == []


def test_c_claim_check_filled_in():
    path = Path("docs/claim_check.md")
    text = path.read_text(encoding="utf-8")
    rows = [l for l in text.splitlines() if l.startswith("|") and not set(l) <= set("|-: ")]
    assert len(rows) - 1 >= 10, "check at least 10 statements"
    assert "___" not in text, "fill in every ___"


# ---------- Challenge 2: two reusable skills ----------

def test_ch2_data_validation_skill_complete():
    assert check_skills.skill_problems("data-validation") == []


def test_ch2_sql_quality_check_skill_complete():
    assert check_skills.skill_problems("sql-quality-check") == []


def test_ch2_skill_review_record_filled_in():
    assert check_skills.review_problems() == []


# ---------- Capstone: the pull request summary ----------

def test_pr_summary_has_quality_evidence():
    text = Path("docs/pr_summary.md").read_text(encoding="utf-8")
    for heading in ["## What changed", "## Why", "## Quality evidence", "## Risks", "## How to review"]:
        assert heading in text, f"missing heading {heading}"
    assert "___" not in text, "fill in every ___"
    assert "%" in text and "of 6" in text, "quote your coverage % and planted bugs caught (x of 6)"
