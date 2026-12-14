"""Day 9 guided lab C: what the chat window does with one question.

No Chainlit here, so the tests can check it. app/chat.py (the chat window) calls these.
Flow: question -> check it (Day 7) -> 3 paragraphs (Day 5) -> grounded prompt (Day 6) -> reply text -> stream it
"""
from __future__ import annotations

import os
import re
from pathlib import Path

from pydantic import ValidationError

from app.answer import ask, load_test_set
from app.retrieve import top_chunks
from app.schemas import REFUSAL, GroundedAnswer
from app.validate_input import QuestionIn

ROOT = Path(__file__).parent.parent
TEMPLATE = ROOT / "prompts" / "grounded_answer.md"
OFFLINE_NOTE = (
    "Offline mode knows only the 33 saved questions. "
    "Pick a starter question, or set CHAT_PROVIDER to anthropic or gemini."
)
STARTERS = ["Q01", "Q02", "Q13", "O1"]


def provider() -> str:
    """Given. Which model to call: CHAT_PROVIDER in the environment, else replay (no key)."""
    return os.environ.get("CHAT_PROVIDER", "replay")


def starter_questions() -> list[str]:
    """Given. The 4 questions shown as buttons when a chat starts."""
    items = {i["id"]: i["question"] for i in load_test_set()}
    return [items[i] for i in STARTERS]


def format_reply(parsed: GroundedAnswer | None) -> str:
    """C1. The text the manager sees for one answer.

    - parsed is None (the model broke the contract):
      "Sorry, I could not read the answer. Please ask again."
    - parsed.refused is True:
      REFUSAL, then a space, then "Try a question about promotions, opening hours or the sales data."
    - otherwise: parsed.answer, then a blank line, then "Sources: " and the citations joined with "; ".
    """
    if parsed is None:
        return "Sorry, I could not read the answer. Please ask again."
    if parsed.refused:
        return REFUSAL + " Try a question about promotions, opening hours or the sales data."
    return parsed.answer + "\n\nSources: " + "; ".join(parsed.citations)


def stream_words(text: str):
    """C2. Give the text back one word at a time, for streaming.

    Yield each word together with the spaces or line breaks after it,
    so that "".join(stream_words(text)) == text exactly.
    Example: "Hi there\\n\\nok" -> "Hi ", "there\\n\\n", "ok"
    """
    yield from re.findall(r"\S+\s*", text)


def answer_question(question: str, provider_name: str = "replay") -> tuple[str, bool]:
    """C3. Answer one question typed in the chat. Return (reply text, refused).

    1. Check the question with QuestionIn (Day 7). If it fails, return
       ("Please type a question of 3 to 500 characters.", True).
    2. If the question is one of the 33 saved questions (same text), use that item.
       Otherwise, if provider_name is "replay", return (OFFLINE_NOTE, True).
       Otherwise build an item: {"id": "live", "question": ..., "chunks": top_chunks(question)}.
    3. Call ask(TEMPLATE, item, provider_name). It returns (prompt, raw, parsed).
    4. Return (format_reply(parsed), refused), where refused is True if parsed is None or parsed.refused.
    """
    try:
        question = QuestionIn(question=question).question
    except ValidationError:
        return "Please type a question of 3 to 500 characters.", True
    known = {i["question"]: i for i in load_test_set()}
    if question in known:
        item = known[question]
    elif provider_name == "replay":
        return OFFLINE_NOTE, True
    else:
        item = {"id": "live", "question": question, "chunks": top_chunks(question)}
    _, _, parsed = ask(TEMPLATE, item, provider_name)
    return format_reply(parsed), parsed is None or parsed.refused
