"""Cost report for the store assistant. Given: do not edit.

For each of the 33 test questions it builds the real prompt (prompts/grounded_answer.md
+ the 3 Day 5 paragraphs), estimates tokens in, and estimates tokens out from the
saved reply. Then it prices the traffic on every model, and on your routing rule.

Run:  python -m app.cost_report
      python -m app.cost_report --per-day 2000
Needs Challenge 1 (app/cost.py). The routed line needs Challenge 2 (app/routing.py).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from app.answer import load_test_set
from app.answer_lab import fill_template
from app.cost import MODELS, estimate_tokens, monthly_cost, query_cost
from app.routing import BUDGET_PER_MONTH, CHEAP_MODEL, QUESTIONS_PER_DAY, route_model

ROOT = Path(__file__).parent.parent


def traffic(template_path: Path) -> list[tuple[str, int, int]]:
    """(question, tokens in, tokens out) for each test question."""
    template = template_path.read_text(encoding="utf-8")
    replies = {}
    for line in (ROOT / "eval" / "replay" / "grounded_answer.jsonl").read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        replies[row["id"]] = row["output"]
    rows = []
    for item in load_test_set():
        prompt = fill_template(template, item["question"], item["chunks"])
        rows.append((item["question"], estimate_tokens(prompt), estimate_tokens(replies[item["id"]])))
    return rows


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--template", default=ROOT / "prompts" / "grounded_answer.md", type=Path)
    p.add_argument("--per-day", default=QUESTIONS_PER_DAY, type=int)
    args = p.parse_args()

    rows = traffic(args.template)
    n = len(rows)
    avg_in = sum(r[1] for r in rows) / n
    avg_out = sum(r[2] for r in rows) / n
    print(f"Prompt: {Path(args.template).name}   questions: {n}")
    print(f"Average per call: {avg_in:.0f} tokens in, {avg_out:.0f} tokens out (estimate: 4 characters = 1 token)")
    print(f"Traffic: {args.per_day:,} questions a day x 30 days\n")
    print(f"{'model':<20}{'per query $':>13}{'per 1,000 $':>13}{'per month $':>13}")
    for model in MODELS:
        per_q = sum(query_cost(i, o, model) for _, i, o in rows) / n
        print(f"{model:<20}{per_q:>13.5f}{per_q * 1000:>13.2f}{monthly_cost(per_q, args.per_day):>13.2f}")
    try:
        chosen = [route_model(q) for q, _, _ in rows]
    except NotImplementedError:
        print("\nrouted mix: not built yet (Challenge 2)")
        return
    per_q = sum(query_cost(i, o, m) for (_, i, o), m in zip(rows, chosen)) / n
    month = monthly_cost(per_q, args.per_day)
    strong = sum(1 for m in chosen if m != CHEAP_MODEL)
    print(f"{'routed mix':<20}{per_q:>13.5f}{per_q * 1000:>13.2f}{month:>13.2f}")
    print(f"\nYour rule sent {strong} of {n} questions to the strong model.")
    verdict = "UNDER" if month < BUDGET_PER_MONTH else "OVER"
    print(f"Budget ${BUDGET_PER_MONTH:.0f} a month: {verdict} (${month:.2f})")


if __name__ == "__main__":
    main()
