"""Day 18. Given: do not edit. A stand-in model, so the pipeline runs live with no API key.

    call_model(prompt, "standin")  ->  the reply text

It behaves like a small, cheap model:
- It sees ONLY the prompt text. It cannot search, and it has no memory.
- It finds the evidence lines in the prompt and the line that starts with "Question:".
  An evidence line looks like:  [<citation>] <text>
- It picks the evidence line that shares the most words with the question, and answers with its
  sentence that shares the most words with the question (two if they tie).
- It follows a rule ONLY if the prompt states that rule clearly. Leave a rule out and it misbehaves.
- Like many small models, when it uses two sources in one answer it often cites only one of them.

It is not a real language model. It is plain code, so every run gives the same reply.
With a key, swap it for a real model: --provider gemini or --provider anthropic.
"""
from __future__ import annotations

import json
import re

from app.retrieve import STOPWORDS, _stem
from app.schemas import REFUSAL

EVIDENCE_LINE = re.compile(r"^\[([^\[\]]+)\]\s+(\S.*)$")
SENTENCE_END = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9])")
BIG_NUMBER = re.compile(r"\b\d{4,}\b(?![-:])")
NUMBER_WORDS = ("sales", "sold", "revenue", "turnover", "customers", "how much", "average", "per day", "uplift")


def _words(text: str) -> set[str]:
    return {_stem(w) for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOPWORDS and not w.isdigit()}


def _has(prompt: str, *phrases: str) -> bool:
    low = prompt.lower()
    return any(p in low for p in phrases)


def _rounded(text: str) -> str:
    """What a careless model does with numbers: 21730 -> 'about 21,700'."""
    return BIG_NUMBER.sub(lambda m: f"about {round(int(m.group()), -2):,}", text)


def generate(prompt: str) -> str:
    lines = prompt.splitlines()
    question = next((l.split(":", 1)[1].strip() for l in reversed(lines) if l.startswith("Question:")), "")
    evidence = [(m.group(1), m.group(2)) for m in (EVIDENCE_LINE.match(l.strip()) for l in lines) if m]
    if not question or not evidence:
        return "Sorry, I cannot see any question or documents in what you sent me."

    wants_json = _has(prompt, "json")
    cites_each = _has(prompt, "after every fact", "after each fact")
    exact_numbers = _has(prompt, "exactly as written", "copy numbers", "do not round")
    may_refuse = re.search(r"\brefuse\b", prompt.lower()) is not None

    q_words = _words(question)
    is_number = any(w in question.lower() for w in NUMBER_WORDS)
    facts = [(c, t) for c, t in evidence if c.startswith("sales table")]
    docs = [(c, t) for c, t in evidence if not c.startswith("sales table")]

    picked: list[tuple[str, str]] = []
    if is_number and facts:
        cite, text = facts[0]
        parts = SENTENCE_END.split(text)
        picked.append((cite, " ".join(p for p in parts[:2])))
        extra = [p for p in parts[2:] if _words(p) & q_words]
        if extra:
            picked.append((cite, " ".join(extra)))
    best, best_score = None, 0
    for cite, text in docs:
        score = len(_words(f"{cite} {text}") & q_words)
        if score > best_score:
            best, best_score = (cite, text), score
    need = 1 if picked else 2
    if best and best_score >= need:
        cite, text = best
        sentences = SENTENCE_END.split(text)
        overlap = [len(_words(s) & q_words) for s in sentences]
        matched = [s for s, n in zip(sentences, overlap) if n == max(overlap)][:2]
        picked.append((cite, " ".join(matched)))

    if not picked:
        if may_refuse:
            reply = {"answer": REFUSAL, "citations": [], "refused": True}
            return json.dumps(reply) if wants_json else REFUSAL
        cite, text = evidence[0]
        picked = [(cite, SENTENCE_END.split(text)[0])]

    first_cite = picked[0][0]
    sources = list(dict.fromkeys(c for c, _ in picked))
    parts = []
    for i, (cite, text) in enumerate(picked):
        text = text if exact_numbers else _rounded(text)
        if cites_each and (i == 0 or cite == first_cite):
            parts.append(f"{text} [{cite}]")
        else:
            parts.append(text)
    answer = " ".join(parts)
    if not cites_each:
        answer = f"{answer} [{first_cite}]"
    citations = [first_cite] if len(sources) > 1 else sources
    if not wants_json:
        return answer
    return json.dumps({"answer": answer, "citations": citations, "refused": False})
