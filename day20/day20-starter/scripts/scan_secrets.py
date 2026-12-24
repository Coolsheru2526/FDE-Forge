"""A tiny secret scanner. Run:  python scripts/scan_secrets.py app config scripts

It looks for text that looks like a key, token or webhook. It cannot see
logic problems (eval, unsafe paths, TLS off). Those need your eyes.
Real teams use tools like gitleaks or GitHub secret scanning.
"""
import re
import sys
from pathlib import Path

PATTERNS = [
    ("Anthropic key", re.compile(r"sk-ant-[A-Za-z0-9_-]{10,}")),
    ("Google key", re.compile(r"AIza[0-9A-Za-z_-]{10,}")),
    ("Slack webhook", re.compile(r"hooks\.slack\.[a-z]+/services/")),
    ("Secret-looking value", re.compile(
        r"(api_key|apikey|secret|password|token|webhook)\w*[\"']?\s*[:=]\s*[\"'][^\"'\s]{8,}[\"']", re.I)),
]
SKIP_DIRS = {".git", ".venv", "__pycache__", ".pytest_cache"}
SUFFIXES = {".py", ".json", ".md", ".yaml", ".yml", ".toml", ".ipynb", ".txt", ".cfg", ".ini"}


def scan(paths: list[str]) -> list[str]:
    findings = []
    for root in paths:
        for path in sorted(Path(root).rglob("*")):
            if any(part in SKIP_DIRS for part in path.parts) or not path.is_file():
                continue
            if path.suffix not in SUFFIXES:
                continue
            for n, line in enumerate(path.read_text(encoding="utf-8", errors="ignore").splitlines(), start=1):
                kinds = [name for name, pattern in PATTERNS if pattern.search(line)]
                if kinds:
                    findings.append(f"{path.as_posix()}:{n}: {', '.join(kinds)}")
    return findings


if __name__ == "__main__":
    found = scan(sys.argv[1:] or ["."])
    print("\n".join(found) if found else "No secrets found.")
    print(f"\n{len(found)} finding(s).")
    sys.exit(1 if found else 0)
