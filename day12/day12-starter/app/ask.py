"""Capstone: ask any question. Day 5 search finds 3 paragraphs, the prompt makes a grounded answer.

Run:  python -m app.ask "Can I run a promo on a public holiday?" --provider anthropic
      python -m app.ask "..." --provider anthropic --min-score 0.35
--min-score is the Day 5 capstone rule: if the best paragraph scores below it, refuse
without calling the model. 0 (the default) means always call the model.
Replay knows only the 33 test-set questions, typed exactly. Given: do not edit.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from app.answer import ask, load_test_set
from app.retrieve import top_chunks
from app.schemas import REFUSAL


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("question")
    p.add_argument("--template", default=Path("prompts/grounded_answer.md"), type=Path)
    p.add_argument("--provider", default="replay", choices=["replay", "gemini", "anthropic"])
    p.add_argument("--min-score", default=0.0, type=float)
    args = p.parse_args()

    known = {i["question"]: i for i in load_test_set()}
    if args.question in known:
        item = known[args.question]
    elif args.provider == "replay":
        raise SystemExit("Replay knows only the 33 questions in eval/test_set.json. Use --provider gemini or anthropic.")
    else:
        item = {"id": "live", "question": args.question, "chunks": top_chunks(args.question)}

    print(f"Q: {args.question}")
    for c in item["chunks"]:
        print(f"  {c['score']:.3f}  [{c['label']}]")
    if args.min_score > 0 and item["chunks"][0]["score"] < args.min_score:
        print(f"A: {REFUSAL}  (top score {item['chunks'][0]['score']:.3f} < {args.min_score}; model not called)")
        return
    _, raw, parsed = ask(args.template, item, args.provider)
    if parsed is None:
        print("CONTRACT BROKEN. Raw reply:\n" + raw)
        return
    print(f"A: {parsed.answer}")
    print(f"citations: {parsed.citations}   refused: {parsed.refused}")


if __name__ == "__main__":
    main()
