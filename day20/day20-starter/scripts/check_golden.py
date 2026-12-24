"""Day 20. Given: do not edit. Challenge A: are your eval questions usable, and what does the assistant do with them?

  python -m scripts.check_golden            check every eval file, then run your negative and edge questions
  python -m scripts.check_golden --review   count your labels in eval/human_review.json
"""
from __future__ import annotations

import json
import sys

from rag.golden import EVAL, SETS, load_eval, read_set


def review() -> None:
    data = json.loads((EVAL / "human_review.json").read_text(encoding="utf-8"))["answers"]
    claims = [c for a in data for c in a["claims"]]
    labels = [c["label"] for c in claims]
    done = [x for x in labels if x in ("supported", "made up")]
    print(f"Answers: {len(data)}   claims: {len(claims)}")
    print(f"Labelled: {len(done)} of {len(claims)}   supported {labels.count('supported')}   made up {labels.count('made up')}")
    for a in data:
        for c in a["claims"]:
            if c["label"] not in ("supported", "made up"):
                print(f"  {a['id']} not labelled: {c['claim'][:70]}")
    sys.exit(0 if len(done) == len(claims) else 1)


def main() -> None:
    if "--review" in sys.argv:
        review()
    items, problems = load_eval()
    for name in SETS:
        n = len(read_set(name))
        print(f"eval/{name}.json: {n} questions" if n else f"eval/{name}.json: not written yet")
    print(f"Usable: {len(items)}   problems: {len(problems)}")
    for p in problems:
        print(f"  {p}")
    mine = [i for i in items if i["set"] != "golden_set"]
    if not mine:
        return
    from rag.pipeline import answer
    from rag.store import load_store
    from src.dashboard_data import load_kept
    store, df = load_store(), load_kept()
    print("What the assistant does with your questions (noisy model, run 1):")
    for item in mine:
        r = answer(item["question"], store, df, provider="noisy")
        p = r["parsed"]
        did = "no valid reply" if p is None else ("refused" if p.refused else "answered")
        want = "answer" if item["kind"] == "answer" else "refuse"
        ok = (did == "answered") == (want == "answer") and p is not None
        print(f"  {item['id']}  want {want:<7} got {did:<15} {'ok ' if ok else 'BAD'}  {item['question'][:50]}")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
