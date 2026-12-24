"""A/B test two prompt templates on the same 33 test items. Given: do not edit.

Usage:
  python -m app.run_ab --a prompts/answer_v1.md --provider replay          (no key needed)
  python -m app.run_ab --a prompts/answer_v1.md --b prompts/answer_v2.md --provider anthropic
Writes results/ab_results.md for the checkpoint.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from app.answer import ask, load_test_set
from app.score import score_item, summarise

ROOT = Path(__file__).parent.parent


def run(template: Path, provider: str) -> tuple[dict, list[dict]]:
    results = []
    for item in load_test_set():
        _, _, parsed = ask(template, item, provider)
        results.append(score_item(item, parsed))
    return summarise(results), results


def report(name: str, summary: dict, results: list[dict]) -> str:
    lines = [f"## {name}", "", "| metric | value |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in summary.items()]
    lines += ["", "| id | problems |", "|---|---|"]
    for r in results:
        probs = r["hallucinations"] + (["F format error"] if r["format_error"] else []) + (["R over-refusal"] if r["over_refusal"] else [])
        if probs:
            lines.append(f"| {r['id']} | {'; '.join(probs)} |")
    return "\n".join(lines) + "\n"


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--a", required=True, type=Path)
    p.add_argument("--b", type=Path)
    p.add_argument("--provider", default="replay", choices=["gemini", "anthropic", "replay"])
    args = p.parse_args()

    out = [f"# A/B results (provider: {args.provider})", ""]
    sa, ra = run(args.a, args.provider)
    out.append(report(f"A: {args.a.as_posix()}", sa, ra))
    print(f"A {args.a.as_posix()}: {sa}")
    if args.b:
        sb, rb = run(args.b, args.provider)
        out.append(report(f"B: {args.b.as_posix()}", sb, rb))
        print(f"B {args.b.as_posix()}: {sb}")
        cut = 1 - sb["hallucinated"] / sa["hallucinated"] if sa["hallucinated"] else 0.0
        verdict = "PASS" if cut >= 0.5 and sb["over_refusals"] <= 2 and sb["format_errors"] == 0 else "NOT YET"
        line = (f"Hallucinations cut by {cut:.0%} (target 50%), over-refusals in B: {sb['over_refusals']} (max 2), "
                f"format errors in B: {sb['format_errors']} (max 0) -> {verdict}")
        out.append(line)
        print(line)
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results" / "ab_results.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("Saved results/ab_results.md")


if __name__ == "__main__":
    main()
