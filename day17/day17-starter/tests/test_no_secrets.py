"""Guided lab B gate: no secret-looking text in code or config. Do not edit."""
from pathlib import Path

from scripts.scan_secrets import scan

ROOT = Path(__file__).parent.parent


def test_b5_no_secrets_in_code_or_config():
    found = scan([str(ROOT / "app"), str(ROOT / "config"), str(ROOT / "scripts")])
    assert found == [], "Secrets found:\n" + "\n".join(found)


def test_b5_env_file_ignored_by_git():
    lines = [line.strip() for line in (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()]
    assert ".env" in lines
