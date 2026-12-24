"""Day 20. Given: do not edit. The eval gate: run the eval suite, then decide if this version may ship.

  python -m scripts.eval_gate                                         check prompts/rag_answer.md
  python -m scripts.eval_gate --template prompts/rag_answer_tidy.md   check another prompt
  python -m scripts.eval_gate --approve                               check, and if it passes, save it as the approved run

Reads config/eval_thresholds.json (your rules) and config/eval_baseline.json (the last approved run, if any).
Exit code 0 = pass, 1 = fail. GitHub Actions marks the build red when the exit code is not 0.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from rag.gate import check_gate
from rag.pipeline import TEMPLATE
from scripts.eval_run import print_report, run_suite, save

THRESHOLDS, BASELINE = Path("config/eval_thresholds.json"), Path("config/eval_baseline.json")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--template", type=Path, default=TEMPLATE)
    p.add_argument("--provider", default="noisy")
    p.add_argument("--approve", action="store_true")
    a = p.parse_args()
    if not THRESHOLDS.exists():
        print(f"No {THRESHOLDS} yet. Write your thresholds first.")
        sys.exit(2)
    thresholds = json.loads(THRESHOLDS.read_text(encoding="utf-8"))
    baseline = json.loads(BASELINE.read_text(encoding="utf-8")) if BASELINE.exists() else None
    out = run_suite(a.template, a.provider, 3, "gate")
    print_report(out)
    save(out)
    fails = check_gate(out["summary"], thresholds, baseline)
    print(f"Approved run: {'config/eval_baseline.json' if baseline else 'none yet'}")
    if fails:
        print("GATE: FAIL")
        for f in fails:
            print(f"  - {f}")
        sys.exit(1)
    print("GATE: PASS")
    if a.approve:
        BASELINE.write_text(json.dumps(out["summary"], indent=1) + "\n", encoding="utf-8")
        print(f"Saved this run as the approved run: {BASELINE}")


if __name__ == "__main__":
    main()
