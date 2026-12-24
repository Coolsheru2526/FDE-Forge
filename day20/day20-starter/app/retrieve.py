"""Day 5 search, packed into one file so Day 6 can use it. Given: do not edit.

This is the Day 5 pipeline with the Day 5 answer-key setting:
    S1 Load -> S3 Chunk (40 words, overlap 8, split at headings) -> S4 Embed (toy) -> S6 Search (top 3)
It uses the toy embedder (word counts), so everyone gets the same 3 paragraphs.
FAISS is not needed here: with 40 chunks, one matrix product finds the closest ones.
"""
from __future__ import annotations

import re
import zlib
from pathlib import Path

import numpy as np

DOCS = Path(__file__).parent.parent / "data" / "docs"
STOPWORDS = set(
    "a an and are as at be by can do does for from has have how i if in is it its my "
    "of on or our so that the their them then there they this to was we what when "
    "where which who why will with you your".split()
)


def _stem(word: str) -> str:
    for end in ("ing", "ed", "es", "s"):
        if word.endswith(end) and len(word) - len(end) >= 3:
            return word[: -len(end)]
    return word


def embed(texts: list[str], dim: int = 256) -> np.ndarray:
    """Toy embedder from Day 5: count words into 256 buckets, scale to length 1."""
    out = np.zeros((len(texts), dim), dtype="float32")
    for row, text in enumerate(texts):
        for word in re.findall(r"[a-z0-9]+", text.lower()):
            if word not in STOPWORDS:
                out[row, zlib.crc32(_stem(word).encode()) % dim] += 1.0
    lengths = np.linalg.norm(out, axis=1, keepdims=True)
    lengths[lengths == 0] = 1.0
    return out / lengths


def _windows(words: list[str], size: int, overlap: int) -> list[list[str]]:
    step, out = size - overlap, []
    for start in range(0, len(words), step):
        out.append(words[start : start + size])
        if start + size >= len(words):
            break
    return out


def load_chunks(size: int = 40, overlap: int = 8) -> list[dict]:
    """S1 Load + S3 Chunk. Each chunk: {"label": "file > section", "text": "Title > Section: ..."}."""
    chunks = []
    for path in sorted(DOCS.glob("*.md")):
        lines = path.read_text(encoding="utf-8").strip().splitlines()
        title = lines[0].lstrip("# ").strip()
        for block in re.split(r"\n(?=## )", "\n".join(lines[1:]).strip()):
            body = [x for x in block.strip().splitlines() if x.strip()]
            if not body:
                continue
            head = body[0][3:].strip() if body[0].startswith("## ") else ""
            text = " ".join(body[1:] if body[0].startswith("## ") else body)
            for w in _windows(text.split(), size, overlap):
                chunks.append({"label": f"{path.name} > {head}", "text": f"{title} > {head}: {' '.join(w)}"})
    return chunks


def top_chunks(question: str, k: int = 3) -> list[dict]:
    """S4 Embed + S6 Search. The k closest chunks, best first, each with its cosine score."""
    chunks = load_chunks()
    scores = embed([c["text"] for c in chunks]) @ embed([question])[0]
    best = np.argsort(-scores, kind="stable")[:k]
    return [{"label": chunks[i]["label"], "score": round(float(scores[i]), 3), "text": chunks[i]["text"]} for i in best]
