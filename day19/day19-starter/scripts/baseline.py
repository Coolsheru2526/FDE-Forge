"""Day 18. Given: do not edit. Run the 50 golden questions through the live pipeline and grade them.

  python -m scripts.baseline                              the stand-in model, your prompts/rag_answer.md
  python -m scripts.baseline --template prompts/x.md      try another prompt template
  python -m scripts.baseline --k 5                        send 5 chunks instead of 3
  python -m scripts.baseline --provider gemini            a real model (needs GEMINI_API_KEY in .env)

Writes results/baseline.json (every answer and grade) and results/baseline.md (the table).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from rag.baseline import STAGES, grade, load_golden, summarise
from rag.pipeline import TEMPLATE, answer
from rag.store import load_store
from src.dashboard_data import load_kept

OUT = Path("results")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--template", type=Path, default=TEMPLATE)
    p.add_argument("--provider", default="standin", choices=["standin", "gemini", "anthropic"])
    p.add_argument("--k", type=int, default=3)
    args = p.parse_args()
    store, df = load_store(), load_kept()
    template = args.template.read_text(encoding="utf-8")
    rows = []
    for item in load_golden():
        r = answer(item["question"], store, df, template, args.provider, args.k)
        g = grade(item, r)
        rows.append({**g, "question": item["question"], "route_taken": r["route"],
                     "evidence": [e["cite"] for e in r["evidence"]],
                     "answer": r["parsed"].answer if r["parsed"] else r["raw"], "problems": r["problems"]})
    s = summarise(rows)
    OUT.mkdir(exist_ok=True)
    (OUT / "baseline.json").write_text(json.dumps({"summary": s, "rows": rows}, indent=1), encoding="utf-8")
    lines = ["| id | stage | question |", "|---|---|---|"]
    lines += [f"| {r['id']} | {r['stage']} | {r['question']} |" for r in rows]
    (OUT / "baseline.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Template: {args.template.as_posix()}   provider: {args.provider}   k: {args.k}")
    print(f"Baseline: {s['pass']} of {s['questions']} pass   score {s['score']:.2f}")
    print("Failed at: " + "   ".join(f"{st} {s[st]}" for st in STAGES))
    for st in STAGES:
        ids = [r["id"] for r in rows if r["stage"] == st]
        if ids:
            print(f"  {st:<9} {' '.join(ids)}")
    print("Saved results/baseline.json and results/baseline.md")


if __name__ == "__main__":
    main()
