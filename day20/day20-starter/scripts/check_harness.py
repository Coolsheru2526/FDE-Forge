"""Day 20. Given: do not edit. Challenge D: does a test file (an eval harness) catch real bugs in the scorer?

  python -m scripts.check_harness drafts/copilot_test_evals.py     Copilot's first draft
  python -m scripts.check_harness tests/test_eval_harness.py       your reviewed version

Step 1 runs the tests on the real rag/evals.py. They must all pass.
Step 2 plants one bug at a time (scripts/eval_bugs.py) and runs the tests again.
A bug is "caught" when at least one test fails. The file on disk never changes.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from scripts.eval_bugs import BUGS


def run_pytest(test_file: str, bug: str | None = None) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    env.pop("PLANT_EVAL_BUG", None)
    if bug:
        env["PLANT_EVAL_BUG"] = bug
    cmd = [sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", "-p", "scripts.plant_eval_bug",
           "--rootdir", ".", "-c", "pytest.ini", test_file]
    return subprocess.run(cmd, capture_output=True, text=True, env=env)


def main() -> None:
    if len(sys.argv) != 2:
        print("Use: python -m scripts.check_harness <test file>")
        sys.exit(2)
    test_file = sys.argv[1]
    print(f"Checking {test_file}")
    if not Path(test_file).exists():
        print(f"  {test_file} does not exist yet.")
        sys.exit(1)
    real = run_pytest(test_file)
    last = re.sub(r" in [0-9.]+s.*$", "", (real.stdout.strip().splitlines() or ["(no output)"])[-1])
    if real.returncode != 0:
        print(f"  Step 1, real code: FAIL ({last})")
        for line in real.stdout.splitlines():
            if line.startswith("FAILED") or line.startswith("E "):
                print(f"    {line[:110]}")
        print("  The tests must pass on the real code first. Decide: is the test wrong, or the code?")
        sys.exit(1)
    print(f"  Step 1, real code: {last}")
    print("  Step 2, planted bugs:")
    with ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(lambda b: run_pytest(test_file, b[0]), BUGS))
    caught = 0
    for (bug_id, what, *_), res in zip(BUGS, results):
        if res.returncode == 4:
            print(f"    {bug_id} could not be planted: {res.stderr.strip().splitlines()[-1]}")
            continue
        hit = res.returncode not in (0, 5)
        caught += hit
        print(f"    {bug_id} {'caught' if hit else 'MISSED'}  {what}")
    print(f"Planted bugs caught: {caught} of {len(BUGS)}")
    sys.exit(0 if caught == len(BUGS) else 1)


if __name__ == "__main__":
    main()
