"""Day 12. Given: do not edit. Is Sprint 1 done? Checks the repo against docs/definition_of_done.md.

  python -m scripts.check_done            all 8 items (D1 runs the whole test suite: about 30 seconds)
  python -m scripts.check_done --quick    skips D1

Each item prints PASS or FAIL and, when it fails, exactly what is missing.
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

from scripts.check_locked import changed_files
from scripts.scan_secrets import scan
from src.claims import cause_words

SECRET_DIRS = ["app", "config", "scripts", "src", "docs", "show_and_tell"]
WRITEUPS = ["results/promo_writeup.md", "results/insight_pack.md"]
COST_SHEET = Path("show_and_tell/cost_sheet.md")
INSTRUCTIONS = Path(".github/copilot-instructions.md")
README = Path("README.md")
TODAY_FILES = ["app/flow.py", "app/smoke.py"]
FLOW_COMMANDS = ["python -m uvicorn app.api:app", "python -m app.smoke",
                 "python -m streamlit run app/dashboard.py", "python -m chainlit run app/chat.py"]


def tests_and_coverage() -> list[str]:
    """D1. Every test passes and coverage is 70% or more."""
    cmd = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--cov", "--cov-report=term"]
    out = subprocess.run(cmd, capture_output=True, text=True).stdout
    problems = []
    failed = re.search(r"(\d+) failed", out)
    errors = re.search(r"(\d+) errors?", out)
    if failed:
        problems.append(f"{failed.group(1)} test(s) fail")
    if errors:
        problems.append(f"{errors.group(1)} test error(s)")
    total = re.search(r"^TOTAL\s.*?(\d+(?:\.\d+)?)%", out, flags=re.M)
    if not total:
        problems.append("no coverage total: is pytest-cov installed?")
    elif float(total.group(1)) < 70:
        problems.append(f"coverage {total.group(1)}% is below 70%")
    return problems


def locked_problems() -> list[str]:
    """D2. No UAT-locked file has changed."""
    _, bad = changed_files()
    return [f"changed: {name}" for name in bad]


def secret_problems() -> list[str]:
    """D3. No secret in the code, config or docs, and .env can never be committed."""
    problems = [f"secret-looking text at {hit}" for hit in scan([d for d in SECRET_DIRS if Path(d).exists()])]
    ignored = Path(".gitignore").read_text(encoding="utf-8").splitlines() if Path(".gitignore").exists() else []
    if ".env" not in [line.strip() for line in ignored]:
        problems.append(".env is not in .gitignore")
    return problems


def answer_problems() -> list[str]:
    """D4. Through the API: every out-of-scope question (O1 to O8) is refused,
    and every answer that is not refused has at least one source."""
    from fastapi.testclient import TestClient

    from app.answer import load_test_set
    from app.api import app
    from app.api_security import rate_limit, require_api_key

    app.dependency_overrides[require_api_key] = lambda: "done-check"
    app.dependency_overrides[rate_limit] = lambda: None
    problems = []
    try:
        with TestClient(app) as client:
            for item in load_test_set():
                body = client.post("/ask", json={"question": item["question"]}).json()
                if item["id"].startswith("O") and not body.get("refused"):
                    problems.append(f"{item['id']} is out of scope but was answered")
                if not body.get("refused") and not body.get("sources"):
                    problems.append(f"{item['id']} was answered with no source")
    finally:
        app.dependency_overrides.pop(require_api_key, None)
        app.dependency_overrides.pop(rate_limit, None)
    return problems


def association_problems() -> list[str]:
    """D5. Promotion findings are written as associations: no cause words."""
    problems = []
    for name in WRITEUPS:
        path = Path(name)
        if not path.exists():
            problems.append(f"{name} is missing")
            continue
        for line, words in cause_words(path.read_text(encoding="utf-8")):
            problems.append(f"{name}:{line} cause word '{words}'")
    return problems


def cost_problems() -> list[str]:
    """D6. The cost sheet is filled in: no blanks left, and 3 numbers in every row of the Results table."""
    if not COST_SHEET.exists():
        return [f"{COST_SHEET} is missing"]
    text = COST_SHEET.read_text(encoding="utf-8")
    problems = []
    if "___" in text:
        problems.append(f"{COST_SHEET} still has {text.count('___')} blank(s) ___")
    in_table = False
    for line in text.splitlines():
        if line.startswith("| Option"):
            in_table = True
            continue
        if in_table and line.startswith("|---"):
            continue
        if in_table and line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            numbers = [c for c in cells[1:] if re.fullmatch(r"\$?[0-9][0-9,]*(\.[0-9]+)?", c)]
            if len(numbers) < 3:
                problems.append(f"Results row '{cells[0]}' needs 3 numbers")
        elif in_table:
            in_table = False
    return problems


def instruction_problems() -> list[str]:
    """D7. copilot-instructions.md names the UAT-locked files and today's files."""
    if not INSTRUCTIONS.exists():
        return [f"{INSTRUCTIONS} is missing"]
    text = INSTRUCTIONS.read_text(encoding="utf-8")
    problems = []
    if "UAT-locked" not in text:
        problems.append("no UAT-locked section")
    for name in ["tests/", "src/report.py"]:
        if name not in text:
            problems.append(f"UAT-locked list does not name {name}")
    for name in TODAY_FILES:
        if name not in text:
            problems.append(f"does not name today's file {name}")
    return problems


def readme_problems() -> list[str]:
    """D8. README.md has a "Run the whole flow" section with the 4 commands, the smoke test included."""
    if not README.exists():
        return ["README.md is missing"]
    text = README.read_text(encoding="utf-8")
    match = re.search(r"^## Run the whole flow\n(.*?)(?=^## |\Z)", text, flags=re.M | re.S)
    if not match:
        return ['README.md has no "## Run the whole flow" section']
    return [f"the section does not give: {cmd}" for cmd in FLOW_COMMANDS if cmd not in match.group(1)]


ITEMS = [
    ("D1", "All tests pass, coverage 70% or more", tests_and_coverage),
    ("D2", "Client's UAT-locked files unchanged", locked_problems),
    ("D3", "No secrets in code, config or docs", secret_problems),
    ("D4", "Out-of-scope refused, every answer has a source", answer_problems),
    ("D5", "Promotion findings are associations", association_problems),
    ("D6", "Cost estimate filled in", cost_problems),
    ("D7", "copilot-instructions.md up to date", instruction_problems),
    ("D8", "README says how to run the whole flow", readme_problems),
]


def main() -> None:
    quick = "--quick" in sys.argv
    print("Sprint 1 definition of done")
    done = 0
    checked = 0
    for code, title, check in ITEMS:
        if quick and code == "D1":
            print(f"  {code} SKIP  {title}  (--quick)")
            continue
        checked += 1
        problems = check()
        done += not problems
        print(f"  {code} {'PASS' if not problems else 'FAIL'}  {title}")
        for p in problems:
            print(f"           - {p}")
    print(f"Done: {done} of {checked}")
    sys.exit(0 if done == checked else 1)


if __name__ == "__main__":
    main()
