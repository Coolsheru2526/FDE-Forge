"""Day 18. Given: do not edit. Ask one question through the whole live pipeline and see every stage.

  python -m scripts.ask_day18 "Can a store cancel a promo day?"
  python -m scripts.ask_day18 --show-prompt "What were store 262 sales in July 2015?"
  python -m scripts.ask_day18 --provider gemini "..."      a real model (needs GEMINI_API_KEY in .env)

Uses the saved store (python -m scripts.build_store) and your prompts/rag_answer.md.
"""
from __future__ import annotations

import argparse

from rag.pipeline import answer
from rag.store import load_store
from src.dashboard_data import load_kept


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("question")
    p.add_argument("--provider", default="standin", choices=["standin", "gemini", "anthropic"])
    p.add_argument("--k", type=int, default=3)
    p.add_argument("--show-prompt", action="store_true")
    args = p.parse_args()
    r = answer(args.question, load_store(), load_kept(), provider=args.provider, k=args.k)
    print(f"R2 Evidence ({r['route']}):")
    for e in r["evidence"]:
        score = f"{e['score']:.3f}" if 'score' in e else "fact "
        print(f"  {score}  [{e['cite']}]")
    if args.show_prompt and r["prompt"]:
        print("R3 Prompt:")
        print("  " + r["prompt"].replace("\n", "\n  "))
    print("R4 Reply:")
    print("  " + r["raw"].strip().replace("\n", "\n  "))
    print("R5 Check: " + ("OK" if not r["problems"] else "; ".join(r["problems"])))


if __name__ == "__main__":
    main()
