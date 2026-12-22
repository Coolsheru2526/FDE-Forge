"""Day 11. Given: do not edit. Do your tests catch real bugs?

  python -m scripts.check_tests validate     checks tests/test_validate_edges.py
  python -m scripts.check_tests days         checks tests/test_store_days.py
  python -m scripts.check_tests client       checks the client's tests/test_validate.py

Step 1 runs your tests on the real code. They must all pass.
Step 2 plants one bug at a time (scripts/planted_bugs.py) and runs your tests again.
A bug is "caught" when at least one of your tests fails. The files on disk never change.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from scripts.planted_bugs import TARGETS


def run_pytest(test_file: str, bug: str | None = None) -> subprocess.CompletedProcess:
    """Run one test file in a fresh Python, with one planted bug or none."""
    env = dict(os.environ)
    env.pop("PLANT_BUG", None)
    if bug:
        env["PLANT_BUG"] = bug
    cmd = [sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider",
           "-p", "scripts.plant_bug", test_file]
    return subprocess.run(cmd, capture_output=True, text=True, env=env)


def check(target: str) -> tuple[int, int, list[str]]:
    """Return (caught, planted, report lines) for one target."""
    info = TARGETS[target]
    test_file = info["tests"]
    lines = [f"Checking {test_file}"]
    if not Path(test_file).exists():
        return 0, len(info["bugs"]), lines + [f"  {test_file} does not exist yet."]
    real = run_pytest(test_file)
    last = (real.stdout.strip().splitlines() or ["(no output)"])[-1]
    last = re.sub(r" in [0-9.]+s.*$", "", last)
    if real.returncode != 0:
        lines.append(f"  Step 1, real code: FAIL ({last})")
        lines.append("  Your tests must pass on the real code first. Fix the tests, not the code.")
        return 0, len(info["bugs"]), lines
    lines.append(f"  Step 1, real code: {last}")
    lines.append("  Step 2, planted bugs:")
    bugs = info["bugs"]
    with ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(lambda b: run_pytest(test_file, f"{target}:{b[0]}"), bugs))
    caught = 0
    for (bug_id, what, *_), res in zip(bugs, results):
        if res.returncode == 4:
            lines.append(f"    {bug_id} could not be planted: {res.stderr.strip().splitlines()[-1]}")
            continue
        hit = res.returncode not in (0, 5)
        caught += hit
        lines.append(f"    {bug_id} {'caught' if hit else 'MISSED'}  {what}")
    lines.append(f"Planted bugs caught: {caught} of {len(bugs)}")
    return caught, len(bugs), lines


def main() -> None:
    if len(sys.argv) != 2 or sys.argv[1] not in TARGETS:
        print("Use: python -m scripts.check_tests validate   (or days, or client)")
        sys.exit(2)
    caught, planted, lines = check(sys.argv[1])
    print("\n".join(lines))
    sys.exit(0 if caught == planted else 1)


if __name__ == "__main__":
    main()
