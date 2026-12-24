"""Day 20. Given: do not edit. Does the faithfulness scorer agree with your human labels?

  python -m scripts.agreement

Compares your labels in eval/human_review.json with rag.evals.claim_supported, claim by claim.
"""
from __future__ import annotations

import json

from rag.evals import claim_supported
from rag.golden import EVAL


def main() -> None:
    data = json.loads((EVAL / "human_review.json").read_text(encoding="utf-8"))["answers"]
    rows = []
    for a in data:
        for c in a["claims"]:
            if c["label"] not in ("supported", "made up"):
                continue
            machine = "supported" if claim_supported(c["claim"], a["evidence"]) else "made up"
            rows.append((a["id"], c["label"], machine, c["claim"]))
    agree = [r for r in rows if r[1] == r[2]]
    print(f"Scorer agrees with you on {len(agree)} of {len(rows)} labelled claims")
    for rid, human, machine, claim in rows:
        if human != machine:
            print(f"  {rid}  you: {human:<9}  scorer: {machine:<9}  {claim[:80]}")


if __name__ == "__main__":
    main()
