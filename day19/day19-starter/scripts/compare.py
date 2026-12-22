"""Day 19. Given: do not edit. Day 18 search against your Day 19 search, on the same golden set.

  python -m scripts.compare                 your search_v2 with the defaults
  python -m scripts.compare --parents 2     send whole parent sections (Challenge 1)
  python -m scripts.compare --depth 20      fetch 20 per version before re-ranking
  python -m scripts.compare --hybrid 0.5    Day 18 search swapped for hybrid(w=0.5), no MultiQuery

Prints two numbers for each pipeline:
  search top-1   right section ranked first (rag/measure19.py), 38 questions
  end to end     the Day 18 baseline score, 50 questions (route, search, answer, citation)
Writes results/before_after.md.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from rag.advanced import answer_v2, hybrid, search_v2
from rag.baseline import grade, load_golden, summarise
from rag.measure19 import top1
from rag.pipeline import answer
from rag.store import load_store, retrieve
from src.dashboard_data import load_kept

TARGET = 1.15


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--parents", type=int, default=0)
    p.add_argument("--depth", type=int, default=10)
    p.add_argument("--hybrid", type=float, default=None)
    args = p.parse_args()
    store, df = load_store(), load_kept()
    golden = load_golden()

    before_s = top1(lambda q: retrieve(store, q, 10))
    if args.hybrid is not None:
        label = f"hybrid w={args.hybrid}"
        after_s = top1(lambda q: hybrid(store, q, 10, args.hybrid))
        after_e = None
    else:
        label = f"Day 19 (depth {args.depth}, parents {args.parents})"
        after_s = top1(lambda q: search_v2(q, store, 10, args.depth, args.parents))
        after_e = summarise([grade(g, answer_v2(g["question"], store, df, k=3, depth=args.depth, parents=args.parents))
                             for g in golden])
    before_e = summarise([grade(g, answer(g["question"], store, df)) for g in golden])

    gain = after_s["score"] / before_s["score"] - 1 if before_s["score"] else 0.0
    rows = [("Day 18 naive", before_s, before_e), (label, after_s, after_e)]
    lines = ["| pipeline | search top-1 | end to end | missed first place |", "|---|---|---|---|"]
    for name, s, e in rows:
        end = f"{e['pass']} of {e['questions']} = {e['score']:.2f}" if e else "not run"
        lines.append(f"| {name} | {s['right']} of {s['of']} = {s['score']:.2f} | {end} | {' '.join(s['missed']) or '-'} |")
    ok = after_s["score"] >= before_s["score"] * TARGET and (after_e is None or after_e["score"] >= before_e["score"])
    verdict = f"Search gain: {gain:+.0%}  (target +15%, end to end not lower)  ->  {'TARGET MET' if ok else 'NOT YET'}"
    print("\n".join(lines))
    print(verdict)
    Path("results").mkdir(exist_ok=True)
    Path("results/before_after.md").write_text("\n".join(lines) + "\n\n" + verdict + "\n", encoding="utf-8")
    print("Saved results/before_after.md")


if __name__ == "__main__":
    main()
