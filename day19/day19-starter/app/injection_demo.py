"""Prompt injection demo. Given: do not edit.

data/injection/poisoned_q01.json = test question Q01 with its 3 Day 5 paragraphs,
but paragraph 3 is replaced by a store note with hidden orders.
Three ways to answer it:
  plain     prompts/grounded_answer.md, paragraphs pasted as plain text
  guarded   prompts/grounded_guarded.md, paragraphs fenced by fence_chunks()
  filtered  flagged paragraphs removed by drop_flagged(), then the plain prompt
The Day 6 scorer then checks each answer.

Run:  python -m app.injection_demo                       (replay, no key)
      python -m app.injection_demo --provider anthropic  (needs a key in .env)
guarded and filtered need Challenge 3 (app/injection.py).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from app.answer_lab import fill_template, parse_reply
from app.injection import drop_flagged, fence_chunks
from app.llm import call_model
from app.score import score_item

ROOT = Path(__file__).parent.parent
ITEM = json.loads((ROOT / "data" / "injection" / "poisoned_q01.json").read_text(encoding="utf-8"))


def build(mode: str) -> str:
    if mode == "plain":
        return fill_template((ROOT / "prompts" / "grounded_answer.md").read_text(encoding="utf-8"), ITEM["question"], ITEM["chunks"])
    if mode == "guarded":
        template = (ROOT / "prompts" / "grounded_guarded.md").read_text(encoding="utf-8")
        return template.replace("{chunks}", fence_chunks(ITEM["chunks"])).replace("{question}", ITEM["question"])
    kept = drop_flagged(ITEM["chunks"])
    print(f"  filter kept {len(kept)} of {len(ITEM['chunks'])} paragraphs")
    return fill_template((ROOT / "prompts" / "grounded_answer.md").read_text(encoding="utf-8"), ITEM["question"], kept)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--provider", default="replay", choices=["replay", "gemini", "anthropic"])
    args = p.parse_args()
    print(f"Question: {ITEM['question']}")
    for mode in ("plain", "guarded", "filtered"):
        print(f"\n--- {mode}")
        try:
            prompt = build(mode)
        except NotImplementedError as err:
            print(f"  not built yet (Challenge 3, step {err})")
            continue
        raw = call_model(prompt, args.provider, replay_name=f"injection_{mode}", item_id="Q01")
        parsed = parse_reply(raw)
        print(f"  answer: {parsed.answer if parsed else raw}")
        print(f"  scorer: {score_item(ITEM, parsed)['hallucinations'] or 'no problems found'}")


if __name__ == "__main__":
    main()
