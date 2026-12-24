"""Day 17, Challenge B: cut documents into chunks that a client can check.

Stage L2 Chunk and L3 Cite. A chunk is a document dict (same keys as in rag/loaders.py) plus two keys:

    "id"    "<source>#<number>", numbered 1, 2, 3 ... within each source file, in order
    "cite"  the label an answer shows, made by cite()

Three ways to cut, so you can compare them with numbers (python -m scripts.compare_chunking):
    fixed     one long text per file, cut every `size` words, `overlap` words shared (sections ignored)
    day5      split at headings, then windows of `size` words (given: what Day 5 did)
    sentence  whole sentences packed together up to `max_words` (never cuts a sentence)
"""
from __future__ import annotations

import re

SENTENCE_END = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9])")


def windows(words: list[str], size: int, overlap: int) -> list[list[str]]:
    """Given (Day 5 S3). Windows of `size` words; each starts size - overlap words after the last."""
    if overlap >= size:
        raise ValueError("overlap must be smaller than size")
    step, out = size - overlap, []
    for start in range(0, len(words), step):
        out.append(words[start : start + size])
        if start + size >= len(words):
            break
    return out


def split_sentences(text: str) -> list[str]:
    """Given. Split text after . ! or ? when the next word starts with a capital letter or a digit."""
    return [s.strip() for s in SENTENCE_END.split(text.strip()) if s.strip()]


def number_chunks(chunks: list[dict]) -> list[dict]:
    """Given. Add "id" (numbered per source file) and "cite" to every chunk, in place. Returns the list."""
    counts: dict[str, int] = {}
    for chunk in chunks:
        counts[chunk["source"]] = counts.get(chunk["source"], 0) + 1
        chunk["id"] = f"{chunk['source']}#{counts[chunk['source']]}"
        chunk["cite"] = cite(chunk)
    return chunks


def chunk_day5(docs: list[dict], size: int = 40, overlap: int = 8) -> list[dict]:
    """Given. The Day 5 way: split at headings first (one document = one section), then word windows."""
    chunks = []
    for doc in docs:
        for window in windows(doc["text"].split(), size, overlap):
            chunks.append({**doc, "text": " ".join(window)})
    return number_chunks(chunks)


# ---------- Challenge B ----------

def cite(chunk: dict) -> str:
    """B1. The citation label for a chunk, built from its fields in this order:

        <source>  then " p.<page>" if page is not None  then " row <row>" if row is not None
        then " > <section>"  then " (version <version>)" if version is not None

    Examples:
        "promo_rules_2015.md > Daily Promo (version 2015)"
        "sop_store_operations_v4.2.txt p.2 > 2. Opening hours (version 4.2)"
        "data_dictionary.csv row 5 > Sales"
    """
    label = chunk["source"]
    if chunk["page"] is not None:
        label += f" p.{chunk['page']}"
    if chunk["row"] is not None:
        label += f" row {chunk['row']}"
    label += f" > {chunk['section']}"
    if chunk["version"] is not None:
        label += f" (version {chunk['version']})"
    return label


def chunk_fixed(docs: list[dict], size: int = 40, overlap: int = 8) -> list[dict]:
    """B2. The naive way: one long text per file, cut into word windows, sections ignored.

    - Take the documents of one file (same "source"), in the order given.
    - Make one list of (word, doc) pairs: every word of every document of that file, in order.
    - Cut that list with windows(pairs, size, overlap). windows() works on any list.
    - Each window becomes one chunk: a copy of the doc of the window's FIRST word,
      with "text" = the window's words joined with one space.
    Windows never mix two files. Then return number_chunks(all chunks).
    """
    chunks, by_file = [], {}
    for doc in docs:
        by_file.setdefault(doc["source"], []).append(doc)
    for file_docs in by_file.values():
        pairs = [(word, doc) for doc in file_docs for word in doc["text"].split()]
        for window in windows(pairs, size, overlap):
            chunks.append({**window[0][1], "text": " ".join(word for word, _ in window)})
    return number_chunks(chunks)


def chunk_by_sentence(docs: list[dict], max_words: int = 60) -> list[dict]:
    """B3. Pack whole sentences, never cut one. For each document:

    - Split its text with split_sentences().
    - Add sentences to the current chunk while its word count stays <= max_words.
    - When the next sentence would push it over max_words, close the chunk and start a new one
      with that sentence. A single sentence longer than max_words is a chunk on its own.
    - Each chunk is a copy of the document dict with "text" = its sentences joined with one space.
    Chunks never mix two documents. Then return number_chunks(all chunks).
    """
    chunks = []
    for doc in docs:
        current: list[str] = []
        for sentence in split_sentences(doc["text"]):
            words = len(" ".join(current + [sentence]).split())
            if current and words > max_words:
                chunks.append({**doc, "text": " ".join(current)})
                current = []
            current.append(sentence)
        if current:
            chunks.append({**doc, "text": " ".join(current)})
    return number_chunks(chunks)


def rules_cut(chunks: list[dict], rules: list[str]) -> list[str]:
    """B4. The client's key rules that no single chunk holds in full.

    A rule is held in full when the rule text appears exactly inside one chunk's "text".
    Return the rules that are not held in full, in the order given. [] means no rule was cut.
    """
    return [rule for rule in rules if not any(rule in chunk["text"] for chunk in chunks)]
