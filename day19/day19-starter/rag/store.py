"""Day 18, Challenge A: a vector store that follows the client's rules.

Stage R1 Store. Day 5 searched a list that was rebuilt on every run. A client cannot work like that:
the store is built once, saved to disk, searched many times, and updated when a document changes.

A store is a dict with two keys:
    "vectors"  a numpy array, one row per chunk (the embedding of that chunk)
    "chunks"   the chunk dicts from data/chunks/chunks.jsonl, in the same order as the rows
Row i of "vectors" always belongs to chunk i of "chunks". Every function here must keep that true.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from app.retrieve import embed
from rag.versions import family, version_key

STORE_DIR = Path(__file__).parent.parent / "data" / "store"


def search_text(chunk: dict) -> str:
    """Given. The text that is embedded for a chunk: its citation, then its text (as Day 17 measured)."""
    return f"{chunk['cite']}: {chunk['text']}"


# ---------- Challenge A ----------

def build_store(chunks: list[dict]) -> dict:
    """A1. Embed every chunk once and keep the rows in chunk order."""
    chunks = [dict(c) for c in chunks]
    vectors = embed([search_text(c) for c in chunks]) if chunks else np.zeros((0, 256), dtype="float32")
    return {"vectors": vectors, "chunks": chunks}


def save_store(store: dict, folder: Path = STORE_DIR) -> None:
    """A2. Save the store so a later run can load it without embedding again."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    np.save(folder / "vectors.npy", store["vectors"])
    with (folder / "chunks.jsonl").open("w", encoding="utf-8") as f:
        for chunk in store["chunks"]:
            f.write(json.dumps(chunk, ensure_ascii=False) + "\n")


def load_store(folder: Path = STORE_DIR) -> dict:
    """A2. Load a store saved by save_store."""
    folder = Path(folder)
    vectors = np.load(folder / "vectors.npy")
    lines = (folder / "chunks.jsonl").read_text(encoding="utf-8").splitlines()
    chunks = [json.loads(line) for line in lines if line.strip()]
    if len(chunks) != len(vectors):
        raise ValueError(f"Store is broken: {len(chunks)} chunks but {len(vectors)} vectors")
    return {"vectors": vectors, "chunks": chunks}


def retrieve(store: dict, question: str, k: int = 3, doc_types: list[str] | None = None) -> list[dict]:
    """A3. The k chunks closest to the question, best first."""
    rows = [i for i, c in enumerate(store["chunks"]) if doc_types is None or c["doc_type"] in doc_types]
    if not rows or k <= 0:
        return []
    scores = store["vectors"][rows] @ embed([question])[0]
    order = sorted(range(len(rows)), key=lambda j: -scores[j])[:k]
    return [{**store["chunks"][rows[j]], "score": round(float(scores[j]), 3)} for j in order]


def replace_family(store: dict, new_chunks: list[dict]) -> tuple[dict, list[str]]:
    """A4. Put a new version of a document into the store without rebuilding it."""
    if not new_chunks:
        return store, []
    incoming = {}
    for c in new_chunks:
        incoming.setdefault(family(c["source"]), c)
    for fam, c in incoming.items():
        for old in store["chunks"]:
            if family(old["source"]) == fam and old["version"] is not None and c["version"] is not None \
                    and version_key(old["version"]) > version_key(c["version"]):
                raise ValueError(f"{c['source']} is older than {old['source']} in the store")
    keep = [i for i, c in enumerate(store["chunks"]) if family(c["source"]) not in incoming]
    removed = sorted({c["source"] for i, c in enumerate(store["chunks"]) if i not in set(keep)})
    added = build_store(new_chunks)
    vectors = np.vstack([store["vectors"][keep], added["vectors"]]) if keep else added["vectors"]
    chunks = [store["chunks"][i] for i in keep] + added["chunks"]
    return {"vectors": vectors, "chunks": chunks}, removed
