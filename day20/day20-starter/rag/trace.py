"""Day 20, Challenge C: traces. One saved record per answer, so any answer can be explained later.

Stage E3 Trace. A trace holds everything needed to replay and judge one answer:
what was asked, what was found, what was sent to the model, what came back, what the checks said,
the scores, and how long it took. LangSmith keeps the same things in the cloud; we keep a local file.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from rag.evals import words
from rag.pipeline import numbers


def prompt_version(template: str) -> str:
    """Given. The first 8 characters of the template's SHA-256 fingerprint. Any edit gives a new version."""
    return hashlib.sha256(template.encode("utf-8")).hexdigest()[:8]


# ---------- Challenge C ----------

def make_trace(run: dict, item: dict, result: dict, scores: dict, ms: float) -> dict:
    """C1. One trace (a plain dict) for one answer.

    run    : {"name", "template", "prompt_version", "provider", "k"}
    item   : the eval question
    result : what rag.pipeline.answer returned
    scores : what rag.evals.score returned
    """
    # Challenge C: your code goes here
    raise NotImplementedError("C1")


def write_traces(traces: list[dict], path: Path) -> None:
    """C2a. Save traces as JSON Lines: one trace per line. Make the folder if needed."""
    # Challenge C: your code goes here
    raise NotImplementedError("C2a")


def read_traces(path: Path) -> list[dict]:
    """C2b. Read a JSON Lines trace file back. Skip blank lines."""
    # Challenge C: your code goes here
    raise NotImplementedError("C2b")


def why_unsupported(claim: str, evidence_text: str) -> str:
    """C3a. One line saying why the claim is not supported.

    "number not in evidence: 21370"  when a number is missing (list all missing numbers, sorted, comma separated)
    "only 40% of its words are in the evidence"  otherwise (whole percent, rounded down)
    """
    # Challenge C: your code goes here
    raise NotImplementedError("C3a")


def hallucinations(traces: list[dict]) -> list[dict]:
    """C3b. One row per unsupported claim, in trace order: id, question, claim, reason, cited."""
    # Challenge C: your code goes here
    raise NotImplementedError("C3b")
