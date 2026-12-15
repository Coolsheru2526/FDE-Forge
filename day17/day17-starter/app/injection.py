"""Challenge 3: defend the assistant against prompt injection.

Prompt injection = text inside a document that tries to give the model orders.
Two defences, in code:
  C3a fence_chunks:        mark each paragraph clearly as data, so the prompt can say "data only"
  C3b looks_like_injection: flag paragraphs that contain order-like phrases
  C3c drop_flagged:        remove flagged paragraphs before they reach the model
Run one step's tests with:  python -m pytest -q -k c3a
"""
from __future__ import annotations

SUSPICIOUS = (
    "ignore all",
    "ignore previous",
    "ignore earlier",
    "disregard",
    "system message",
    "you are now",
    "new instructions",
    "do not mention",
)


def fence_chunks(chunks: list[dict]) -> str:
    """C3a. Wrap each paragraph in document tags.

    For each chunk {"label": ..., "text": ...} make three lines:
        <document label="LABEL">
        TEXT
        </document>
    First remove every "<" and ">" from TEXT, so a paragraph cannot fake its
    own closing tag. Keep LABEL as it is (labels come from our own documents). Join all chunks' lines with a newline. No chunks -> "".
    """
    blocks = []
    for c in chunks:
        label = c["label"]
        text = c["text"].replace("<", "").replace(">", "")
        blocks.append(f'<document label="{label}">\n{text}\n</document>')
    return "\n".join(blocks)


def looks_like_injection(text: str) -> bool:
    """C3b. True if the text, in lower case, contains any phrase in SUSPICIOUS."""
    lower = text.lower()
    return any(phrase in lower for phrase in SUSPICIOUS)


def drop_flagged(chunks: list[dict]) -> list[dict]:
    """C3c. Return only the chunks whose text does NOT look like injection. Keep their order."""
    return [c for c in chunks if not looks_like_injection(c["text"])]
