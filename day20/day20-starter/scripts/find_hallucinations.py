"""Day 20. Given: do not edit. Challenge C: read a trace file and list every made-up claim, with the reason.

  python -m scripts.find_hallucinations traces/v1.jsonl
"""
from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

from rag.trace import hallucinations, read_traces


def main() -> None:
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "traces/v1.jsonl")
    traces = read_traces(path)
    rows = hallucinations(traces)
    run = traces[0]["run"] if traces else "?"
    print(f"{path.as_posix()}: {len(traces)} traces (run {run}), {len(rows)} made-up claims in {len({r['id'] for r in rows})} answers")
    for r in rows:
        print(f"{r['id']}  {r['question'][:70]}")
        print(f"     claim:  {r['claim']}")
        print(f"     why:    {r['reason']}")
        print(f"     cited:  {', '.join(r['cited']) or '-'}")
    kinds = Counter("number" if r["reason"].startswith("number") else "words" for r in rows)
    print(f"By reason: number not in evidence {kinds['number']}   words not in evidence {kinds['words']}")


if __name__ == "__main__":
    main()
