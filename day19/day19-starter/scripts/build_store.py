"""Day 18. Given: do not edit. Build the vector store once, save it, and update it when a document changes.

  python -m scripts.build_store                                         build from data/chunks/chunks.jsonl
  python -m scripts.build_store --update data/incoming/<file>           put one new file into the saved store
  python -m scripts.build_store --search "Can a store cancel a promo day?"   top 3 from the saved store
  python -m scripts.build_store --search "..." --types rules,sop         only those document types
  python -m scripts.build_store --search "..." --k 10                    top 10 instead of top 3

The store is saved in data/store/ (vectors.npy + chunks.jsonl).
"""
from __future__ import annotations

import argparse
import json
import shutil
import tempfile
from collections import Counter
from pathlib import Path

from rag.chunking import chunk_by_sentence
from rag.loaders import load_all
from rag.store import (
    STORE_DIR,
    build_store,
    load_store,
    replace_family,
    retrieve,
    save_store,
)

CHUNKS = Path("data/chunks/chunks.jsonl")


def show_counts(store: dict) -> None:
    counts = Counter(c["doc_type"] for c in store["chunks"])
    print(f"Store: {len(store['chunks'])} chunks, {store['vectors'].shape[1]} numbers each")
    print("       " + "   ".join(f"{t} {n}" for t, n in sorted(counts.items())))
    print("       sources: " + ", ".join(sorted({c["source"] for c in store["chunks"]})))


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--update", type=Path)
    p.add_argument("--search")
    p.add_argument("--types")
    p.add_argument("--k", type=int, default=3)
    args = p.parse_args()
    if args.search:
        types = args.types.split(",") if args.types else None
        for c in retrieve(load_store(), args.search, args.k, types):
            print(f"{c['score']:.3f}  [{c['cite']}]")
        return
    if args.update:
        folder = Path(tempfile.mkdtemp())
        try:
            shutil.copy(args.update, folder / args.update.name)
            new_chunks = chunk_by_sentence(load_all(folder))
        finally:
            shutil.rmtree(folder)
        try:
            store, removed = replace_family(load_store(), new_chunks)
        except ValueError as err:
            print(f"Refused: {err}. The store is unchanged.")
            return
        save_store(store)
        print(f"Added {len(new_chunks)} chunks from {args.update.name}")
        print(f"Removed: {', '.join(removed) if removed else 'nothing'}")
        show_counts(store)
        return
    if not CHUNKS.exists():
        raise SystemExit("No chunks yet. Run python -m scripts.ingest first (Day 17).")
    chunks = [json.loads(line) for line in CHUNKS.read_text(encoding="utf-8").splitlines() if line.strip()]
    store = build_store(chunks)
    save_store(store)
    show_counts(store)
    print(f"Saved to {STORE_DIR.relative_to(Path.cwd()).as_posix() if STORE_DIR.is_relative_to(Path.cwd()) else STORE_DIR}")


if __name__ == "__main__":
    main()
