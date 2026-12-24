"""Day 17. Given: do not edit. Send one client question down the right path and show what an answer could cite.

  python -m scripts.ask_day17 "What were store 262 sales in July 2015?"
  python -m scripts.ask_day17 "Can a store cancel a promo day?"
  python -m scripts.ask_day17 --keep-old "Can a store cancel a promo day?"   (old versions kept)

Number questions -> the sales table (Challenge D). Other questions -> the document chunks (Challenges A-C).
No model is called today: Day 18 writes the answer from what this prints.
"""
from __future__ import annotations

import sys

from rag.measure import search
from rag.sales_facts import is_number_question, parse_store_month, sales_fact


def route(question: str, df=None, chunks=None, keep_old: bool = False) -> list[str]:
    """The lines to print for one question."""
    if is_number_question(question):
        parsed = parse_store_month(question)
        if parsed is None:
            return ["Path: sales table", "Cannot tell which store and month. Ask the client, for example: 'store 262 in July 2015'."]
        if df is None:
            from src.dashboard_data import load_kept
            df = load_kept()
        fact = sales_fact(df, *parsed)
        if fact is None:
            return ["Path: sales table", f"No sales rows for store {parsed[0]} in {parsed[1]}. Say so; do not guess."]
        return ["Path: sales table", f"[{fact['cite']}]", fact["text"]]
    if chunks is None:
        from scripts.ingest import build
        chunks, _ = build(keep_old=keep_old)
    lines = ["Path: documents (top 3)"]
    for c in search(chunks, question):
        lines.append(f"{c['score']:.3f}  [{c['cite']}]")
        lines.append(f"       {c['text'][:110]}")
    return lines


if __name__ == "__main__":
    args = sys.argv[1:]
    keep = "--keep-old" in args
    print("\n".join(route(" ".join(a for a in args if a != "--keep-old"), keep_old=keep)))
