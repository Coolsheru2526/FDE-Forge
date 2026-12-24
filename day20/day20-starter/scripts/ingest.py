"""Day 17. Given: do not edit. Load the client's documents, chunk them and save the chunks for Day 18.

  python -m scripts.ingest                      sentence chunks, old versions dropped (the default)
  python -m scripts.ingest --strategy fixed     try another strategy: fixed, day5 or sentence
  python -m scripts.ingest --keep-old           keep superseded versions (to see the problem)
  python -m scripts.ingest --load-only          stop after L1 Load (Challenge A)

Writes data/chunks/chunks.jsonl: one chunk per line, as JSON.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from rag.chunking import chunk_by_sentence, chunk_day5, chunk_fixed
from rag.loaders import load_all
from rag.versions import drop_superseded

OUT = Path("data/chunks/chunks.jsonl")
STRATEGIES = {"fixed": chunk_fixed, "day5": chunk_day5, "sentence": chunk_by_sentence}


def build(strategy: str = "sentence", keep_old: bool = False) -> tuple[list[dict], list[str]]:
    docs = load_all()
    dropped: list[str] = []
    if not keep_old:
        docs, dropped = drop_superseded(docs)
    return STRATEGIES[strategy](docs), dropped


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--strategy", choices=sorted(STRATEGIES), default="sentence")
    parser.add_argument("--keep-old", action="store_true")
    parser.add_argument("--load-only", action="store_true")
    args = parser.parse_args()
    docs = load_all()
    print(f"L1 Load:  {len(docs)} documents from {len({d['source'] for d in docs})} files")
    for source, count in sorted(Counter(d["source"] for d in docs).items()):
        print(f"          {source}: {count}")
    if args.load_only:
        return
    chunks, dropped = build(args.strategy, args.keep_old)
    print(f"Old versions dropped: {', '.join(dropped) if dropped else 'none'}")
    print(f"L2 Chunk: {len(chunks)} chunks ({args.strategy})")
    print(f"L3 Cite:  first chunk -> {chunks[0]['cite']}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8") as f:
        for chunk in chunks:
            f.write(json.dumps(chunk, ensure_ascii=False) + "\n")
    print(f"Saved {len(chunks)} chunks to {OUT.as_posix()}")


if __name__ == "__main__":
    main()
