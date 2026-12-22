"""Day 19. Given: do not edit. Try the Day 19 search and chat from the terminal.

  python -m scripts.ask_day19 --search "Should we cut our prices when a competitor opens nearby?"
      the versions, the merged pool (top 5) and the re-ranked top 3
  python -m scripts.ask_day19 "What were store 262 sales in July 2015?" "And in June?"
      one chat: each message is a turn; prints how it was asked and the answer
"""
from __future__ import annotations

import argparse

from rag.advanced import answer_v2, multi_query, rerank
from rag.store import load_store, retrieve


def show_search(question: str, store: dict) -> None:
    before = retrieve(store, question, 10)
    found = multi_query(question, store)
    print("Versions:")
    for v in found["versions"]:
        print(f"  - {v}")
    print(f"Day 18 top 3:  " + " | ".join(c["id"] for c in before[:3]))
    print(f"Pool: {len(found['pool'])} chunks. Top 5 after fusion:")
    for c in found["pool"][:5]:
        print(f"  {c['fused']:.4f}  {c['id']}")
    print("After re-rank, top 3:")
    for c in rerank(found["versions"], found["pool"], 3):
        print(f"  {c['rerank']:>2} words  {c['id']}")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("messages", nargs="*")
    p.add_argument("--search")
    args = p.parse_args()
    store = load_store()
    if args.search:
        show_search(args.search, store)
        return
    from src.dashboard_data import load_kept
    df, history = load_kept(), []
    for i, m in enumerate(args.messages, start=1):
        r = answer_v2(m, store, df, history=history)
        history.append(r["asked"])
        text = r["parsed"].answer if r["parsed"] else r["raw"]
        print(f"Turn {i}: {m}")
        print(f"  asked as: {r['asked']}")
        print(f"  route: {r['route']}")
        print(f"  answer: {text}")


if __name__ == "__main__":
    main()
