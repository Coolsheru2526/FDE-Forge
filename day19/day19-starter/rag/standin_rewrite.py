"""Day 19. Given: do not edit. A stand-in model for REWRITING questions, so the lab runs with no API key.

    generate(prompt)  ->  the reply text: one question per line

It behaves like a small, cheap model that is good at following written rules and nothing else:
- It sees ONLY the prompt. It does not know Rossmann's words unless the prompt lists them.
- Word list: lines in the prompt that look like  "- manager words = document words"
  When a question uses the manager words, a version may swap in the document words.
- "N versions" (for example "Write 3 versions"): it writes N different versions. Otherwise one.
- It drops store numbers and months unless the prompt says to keep them
  (a line with "keep" and "store number").
- Chat so far: lines in the prompt that start with "User:" are earlier questions in this chat.
  It fills a missing store number or month from the chat ONLY if the prompt says so
  (a line with "missing" and "chat"). A short follow-up such as "And in June?" then becomes
  the last question with the new month in it.

It is plain code, so every run gives the same reply. A real model does this with its own knowledge.
"""
from __future__ import annotations

import re

from app.retrieve import STOPWORDS, _stem

STORE = re.compile(r"\bstore\s+(\d+)\b", re.IGNORECASE)
MONTH_NAMES = ("january february march april may june july august september october november december").split()
MONTH = re.compile(r"\b(" + "|".join(MONTH_NAMES) + r")\b(?:\s+(\d{4}))?", re.IGNORECASE)
GLOSS = re.compile(r"^\s*-\s*([^=\n]+?)\s*=\s*([^\n]+?)\s*$")
N_VERSIONS = re.compile(r"\b(\d)\s+(?:different\s+)?versions\b", re.IGNORECASE)
FILLER = re.compile(r"\b(then|there|that month|that store|the same)\b", re.IGNORECASE)


def _content(text: str) -> list[str]:
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOPWORDS and not w.isdigit()
            and w not in MONTH_NAMES and w not in ("store", "and", "about", "in")]


def _strip_ids(text: str) -> str:
    text = STORE.sub("the store", text)
    text = MONTH.sub("that month", text)
    return re.sub(r"\s+", " ", text).strip()


def _swap(question: str, glossary: list[tuple[str, str]]) -> tuple[str, list[str]]:
    """Replace manager words with document words. Returns the new text and the document words used."""
    out, used = question, []
    for manager, document in glossary:
        if re.search(r"\b" + re.escape(manager) + r"\b", out, re.IGNORECASE):
            out = re.sub(r"\b" + re.escape(manager) + r"\b", document, out, flags=re.IGNORECASE)
            used.append(document)
    return out, used


def _fill(question: str, chat: list[str]) -> str:
    """Fill a missing store and month from the latest chat turn that has them."""
    last_store = next((m.group(1) for q in reversed(chat) for m in [STORE.search(q)] if m), None)
    last_month = next((m for q in reversed(chat) for m in [MONTH.search(q)] if m and m.group(2)), None)
    has_store, month = STORE.search(question), MONTH.search(question)
    short = len(_content(FILLER.sub(" ", question))) <= 1
    if short and chat:
        base = chat[-1]
        if has_store:
            base = STORE.sub(f"store {has_store.group(1)}", base)
        if month:
            year = month.group(2) or (last_month.group(2) if last_month else "")
            base = MONTH.sub(f"{month.group(1).capitalize()} {year}".strip(), base, count=1)
        return base
    text = FILLER.sub(" ", question).rstrip(" ?").strip()
    text = re.sub(r"\s+", " ", text)
    extra = []
    if not has_store and last_store:
        extra.append(f"store {last_store}")
    if month and not month.group(2) and last_month:
        text = MONTH.sub(f"{month.group(1).capitalize()} {last_month.group(2)}", text, count=1)
    elif not month and last_month:
        extra.append(f"{last_month.group(1).capitalize()} {last_month.group(2)}")
    if extra:
        text += " for " + " in ".join(extra)
    return text + "?"


def generate(prompt: str) -> str:
    lines = prompt.splitlines()
    question = next((l.split(":", 1)[1].strip() for l in reversed(lines) if l.startswith("Question:")), "")
    if not question:
        return "Sorry, I cannot see a question in what you sent me."
    low = prompt.lower()
    glossary = [(m.group(1).strip(), m.group(2).strip()) for m in (GLOSS.match(l) for l in lines) if m]
    chat = [l.split(":", 1)[1].strip() for l in lines if l.startswith("User:")]
    keeps_ids = any("keep" in l and "store number" in l for l in low.splitlines())
    fills = any("missing" in l and "chat" in l for l in low.splitlines())
    n = int(N_VERSIONS.search(prompt).group(1)) if N_VERSIONS.search(prompt) else 1

    if chat and fills:
        question = _fill(question, chat)
    swapped, used = _swap(question, glossary)
    words = _content(question)
    store, month = STORE.search(question), MONTH.search(question)
    ids = " in ".join(x for x in [f"store {store.group(1)}" if store else "", month.group(0) if month else ""] if x)
    tail = f" for {ids}" if ids else ""
    versions = [swapped]
    versions.append(f"{question.rstrip(' ?')} ({', '.join(used)})?" if used else f"What do the rules say about {' '.join(words)}{tail}?")
    versions.append(" ".join(used + words) + f"{tail}?" if used else f"Policy on {' '.join(words[-3:])}{tail}?")
    versions.append(f"Which document covers {' '.join(used or words[:3])}{tail}?")
    out = [v if keeps_ids else _strip_ids(v) for v in versions[:max(1, min(n, 4))]]
    return "\n".join(out)
