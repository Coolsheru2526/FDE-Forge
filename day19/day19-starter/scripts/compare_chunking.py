"""Day 17. Given: do not edit. Compare chunking strategies with numbers.

  python -m scripts.compare_chunking                 the three strategies with their default sizes
  python -m scripts.compare_chunking --size 30       also try fixed and day5 with 30-word windows
  python -m scripts.compare_chunking --max-words 30  also try sentence chunks of at most 30 words
  python -m scripts.compare_chunking --keep-old      keep superseded versions (Challenge C "before")

Columns: chunks made | questions found in the top 3 (of 20) | key rules cut (of 13)
         | chunks with a broken sentence | chunks whose citation points to the wrong place
"""
from __future__ import annotations

import argparse

from rag.chunking import chunk_by_sentence, chunk_day5, chunk_fixed, rules_cut
from rag.loaders import load_all
from rag.measure import broken_sentences, hit_at_k, load_key_rules, load_questions, wrong_citations
from rag.versions import drop_superseded


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--size", type=int)
    parser.add_argument("--overlap", type=int, default=8)
    parser.add_argument("--max-words", type=int)
    parser.add_argument("--keep-old", action="store_true")
    args = parser.parse_args()
    docs = load_all()
    if not args.keep_old:
        docs, _ = drop_superseded(docs)
    runs = [("fixed 40/8", chunk_fixed(docs)), ("day5 40/8", chunk_day5(docs)), ("sentence 60", chunk_by_sentence(docs))]
    if args.size:
        runs.append((f"fixed {args.size}/{args.overlap}", chunk_fixed(docs, args.size, args.overlap)))
        runs.append((f"day5 {args.size}/{args.overlap}", chunk_day5(docs, args.size, args.overlap)))
    if args.max_words:
        runs.append((f"sentence {args.max_words}", chunk_by_sentence(docs, args.max_words)))
    questions, rules = load_questions(), load_key_rules()
    print(f"{'strategy':<14}{'chunks':>7}{'found':>8}{'rules cut':>11}{'broken':>8}{'wrong cite':>12}  missed")
    for name, chunks in runs:
        found, missed = hit_at_k(chunks, questions)
        print(f"{name:<14}{len(chunks):>7}{found:>5}/20{len(rules_cut(chunks, rules)):>8}/13"
              f"{broken_sentences(chunks):>8}{wrong_citations(chunks, docs):>12}  {' '.join(missed) or '-'}")


if __name__ == "__main__":
    main()
