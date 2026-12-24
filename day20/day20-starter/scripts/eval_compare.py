"""Day 20. Given: do not edit. Challenge D: a regression check. Compare two saved eval runs.

  python -m scripts.eval_compare results/eval_v1.json results/eval_tidy.json

Shows each score before and after, and every question that got worse.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

METRICS = ("faithfulness", "relevance", "precision")


def main() -> None:
    old, new = (json.loads(Path(p).read_text(encoding="utf-8")) for p in sys.argv[1:3])
    print(f"Before: {old['run']['name']} (prompt {old['run']['prompt_version']})   After: {new['run']['name']} (prompt {new['run']['prompt_version']})")
    for m in METRICS:
        a, b = old["summary"][m], new["summary"][m]
        flag = "  WORSE" if a is not None and b is not None and b < a else ""
        print(f"  {m:<13} {a} -> {b}{flag}")
    print(f"  made-up answers  {len(old['summary']['hallucinated'])} -> {len(new['summary']['hallucinated'])}")
    before = {r["id"]: r for r in old["scores"]}
    worse = []
    for r in new["scores"]:
        b = before.get(r["id"])
        if not b:
            continue
        if (b["faithfulness"] or 0) > (r["faithfulness"] or 0) or (b["refusal_ok"] and not r["refusal_ok"]):
            worse.append(r)
    print(f"Questions that got worse: {len(worse)}")
    for r in worse:
        claim = r["unsupported"][0] if r["unsupported"] else "refusal changed"
        print(f"  {r['id']}  faithfulness {before[r['id']]['faithfulness']} -> {r['faithfulness']}   {claim[:70]}")


if __name__ == "__main__":
    main()
