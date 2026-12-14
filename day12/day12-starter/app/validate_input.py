"""Guided lab B: check every input before it reaches the model or the disk.

In C terms: never trust a buffer from outside. Check its length and its
characters first, and refuse anything you did not expect.
"""
from __future__ import annotations

import re
from pathlib import Path

from pydantic import BaseModel, Field, field_validator

RESULTS_DIR = (Path(__file__).parent.parent / "results").resolve()
MAX_QUESTION_CHARS = 500


class QuestionIn(BaseModel):
    """B3. Add these rules:
    - question: strip spaces at both ends, then it must be 3 to MAX_QUESTION_CHARS characters
    - question: no control characters (any character with ord() below 32)
    - store_id: optional; if given, 1 to 1115 (the Rossmann store ids)
    """
    question: str
    store_id: int | None = Field(default=None, ge=1, le=1115)

    @field_validator("question")
    @classmethod
    def check_question(cls, value: str) -> str:
        value = value.strip()
        if not 3 <= len(value) <= MAX_QUESTION_CHARS:
            raise ValueError(f"question must be 3 to {MAX_QUESTION_CHARS} characters")
        if any(ord(ch) < 32 for ch in value):
            raise ValueError("question has control characters")
        return value


def safe_output_path(filename: str) -> Path:
    """B4. Return RESULTS_DIR / filename, but only if filename is 1 to 50 letters,
    digits, "_" or "-", then ".json". Anything else (for example "../../.env"
    or "/etc/passwd") -> raise ValueError."""
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,50}\.json", filename):
        raise ValueError(f"Unsafe file name: {filename!r}")
    return RESULTS_DIR / filename
