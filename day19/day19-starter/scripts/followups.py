"""Day 19. Given: do not edit. Three 3-turn chats (eval/followups.json), Day 18 against Day 19.

  python -m scripts.followups

A turn passes when its route is right AND the answer contains the expected number.
Day 18 sees each message alone. Day 19 passes the chat so far to standalone() first.
"""
from __future__ import annotations

import json
from pathlib import Path

from rag.advanced import answer_v2
from rag.pipeline import answer
from rag.store import load_store
from src.dashboard_data import load_kept

CHATS = Path(__file__).parent.parent / "eval" / "followups.json"


def passed(turn: dict, result: dict) -> bool:
    parsed = result["parsed"]
    text = parsed.answer if parsed else result["raw"]
    return result["route"] == turn["route"] and all(w in text for w in turn["must_contain"])


def main() -> None:
    store, df = load_store(), load_kept()
    chats = json.loads(CHATS.read_text(encoding="utf-8"))["chats"]
    old = new = total = 0
    for chat in chats:
        history: list[str] = []
        for i, turn in enumerate(chat["turns"], start=1):
            r18 = answer(turn["message"], store, df)
            r19 = answer_v2(turn["message"], store, df, history=history)
            history.append(r19["asked"])
            a, b = passed(turn, r18), passed(turn, r19)
            old, new, total = old + a, new + b, total + 1
            print(f"{chat['id']} turn {i}: {turn['message']}")
            print(f"    asked as: {r19['asked']}")
            print(f"    Day 18 {'PASS' if a else 'FAIL'}   Day 19 {'PASS' if b else 'FAIL'}")
    print(f"Follow-ups: Day 18 {old} of {total}   Day 19 {new} of {total}")


if __name__ == "__main__":
    main()
