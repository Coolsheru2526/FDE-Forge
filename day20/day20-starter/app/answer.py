"""Ask one test-set question with one prompt template. Given: do not edit.

Run:  python -m app.answer Q01 --template prompts/demo/few_shot.md --provider replay
It prints the 3 paragraphs Day 5 search found, the prompt size, the raw reply,
and the reply checked by Pydantic (or CONTRACT BROKEN).
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from app.answer_lab import fill_template, parse_reply
from app.llm import call_model
from app.schemas import GroundedAnswer

ROOT = Path(__file__).parent.parent


def load_test_set() -> list[dict]:
    return json.loads((ROOT / "eval" / "test_set.json").read_text(encoding="utf-8"))


def ask(template_path: Path, item: dict, provider: str) -> tuple[str, str, GroundedAnswer | None]:
    """Fill the template, call the model, check the reply. Returns (prompt, raw reply, parsed or None)."""
    prompt = fill_template(template_path.read_text(encoding="utf-8"), item["question"], item["chunks"])
    raw = call_model(prompt, provider, replay_name=template_path.stem, item_id=item["id"])
    return prompt, raw, parse_reply(raw)


def show(item: dict, prompt: str, raw: str, parsed: GroundedAnswer | None) -> None:
    print(f"{item['id']}: {item['question']}")
    print("Day 5 search gave these 3 paragraphs:")
    for c in item["chunks"]:
        print(f"  {c['score']:.3f}  [{c['label']}]")
    print(f"prompt: {len(prompt)} characters, about {math.ceil(len(prompt) / 4)} tokens")
    print("raw reply:")
    print("  " + raw.strip().replace("\n", "\n  "))
    if parsed is None:
        print("CONTRACT BROKEN: the reply is not a valid GroundedAnswer")
    else:
        print("checked by Pydantic:")
        print("  " + parsed.model_dump_json(indent=2).replace("\n", "\n  "))


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("item_id", help="A test-set id, like Q01 or O8")
    p.add_argument("--template", required=True, type=Path)
    p.add_argument("--provider", default="replay", choices=["replay", "gemini", "anthropic"])
    args = p.parse_args()
    items = {i["id"]: i for i in load_test_set()}
    if args.item_id not in items:
        raise SystemExit(f"Unknown id {args.item_id}. Ids are in eval/test_set.json.")
    item = items[args.item_id]
    show(item, *ask(args.template, item, args.provider))


if __name__ == "__main__":
    main()
