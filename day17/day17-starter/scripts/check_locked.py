"""Day 11. Given: do not edit. Have any UAT-locked files changed?

  python -m scripts.check_locked

config/locked_files.json lists each locked file with a fingerprint (SHA-256) of its text.
If even one character of a locked file changes, its fingerprint changes and this check fails.
Line endings (Windows or Mac/Linux) do not count as a change.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

LOCK_FILE = Path("config/locked_files.json")


def fingerprint(path: Path) -> str:
    """SHA-256 of the file's text, with Windows line endings turned into plain ones."""
    text = path.read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(text).hexdigest()


def changed_files() -> tuple[int, list[str]]:
    """Return (number of locked files, list of locked files that changed or are missing)."""
    locked = json.loads(LOCK_FILE.read_text(encoding="utf-8"))["files"]
    bad = [name for name, digest in locked.items()
           if not Path(name).exists() or fingerprint(Path(name)) != digest]
    return len(locked), bad


def main() -> None:
    total, bad = changed_files()
    for name in bad:
        print(f"CHANGED  {name}   (undo with: git restore {name})")
    print(f"Locked files: {total} checked, {len(bad)} changed")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
