"""Day 20. Given: do not edit. Run the eval suite: every eval question through the live pipeline, then score it.

  python -m scripts.eval_run                                  your prompts/rag_answer.md, noisy model run 1, k 3
  python -m scripts.eval_run --name tidy --template prompts/rag_answer_tidy.md
  python -m scripts.eval_run --provider noisy:2               a second run of the noisy model
  python -m scripts.eval_run --provider standin               the Day 18 stand-in (never slips)
  python -m scripts.eval_run --provider gemini                a real model (needs GEMINI_API_KEY in .env)

Questions come from eval/golden_set.json, plus eval/negative_set.json and eval/edge_cases.json if you made them.
Writes results/eval_<name>.json, results/eval_<name>.md and traces/<name>.jsonl (once Challenge C is done).
"""
from __future__ import annotations

import argparse
import os
import json
import time
from collections import Counter
from pathlib import Path

from rag.evals import score, summarise
from rag.golden import load_eval
from rag.pipeline import TEMPLATE, answer
from rag.store import load_store
from rag.trace import prompt_version
from src.dashboard_data import load_kept

RESULTS, TRACES = Path("results"), Path("traces")


def run_suite(template_path: Path = TEMPLATE, provider: str = "noisy", k: int = 3, name: str = "v1") -> dict:
    """Run and score every eval question. Returns {"run", "summary", "scores", "traces", "problems", "sets"}."""
    template = template_path.read_text(encoding="utf-8")
    run = {"name": name, "template": Path(os.path.relpath(template_path)).as_posix(), "prompt_version": prompt_version(template),
           "provider": provider, "k": k}
    items, problems = load_eval()
    store, df = load_store(), load_kept()
    scores, traces, tracing = [], [], True
    for item in items:
        start = time.perf_counter()
        result = answer(item["question"], store, df, template, provider, k)
        ms = (time.perf_counter() - start) * 1000
        s = score(item, result)
        scores.append({**s, "set": item["set"], "question": item["question"],
                       "answer": result["parsed"].answer if result["parsed"] else result["raw"]})
        if tracing:
            try:
                from rag.trace import make_trace
                traces.append(make_trace(run, item, result, s, ms))
            except NotImplementedError:
                tracing = False
    return {"run": run, "summary": summarise(scores), "scores": scores, "traces": traces if tracing else None,
            "problems": problems, "sets": dict(Counter(i["set"] for i in items))}


def print_report(out: dict) -> None:
    run, s = out["run"], out["summary"]
    sets = "  ".join(f"{n.replace('_set', '').replace('_', ' ')} {c}" for n, c in out["sets"].items())
    print(f"Eval run {run['name']}   prompt {run['template']} ({run['prompt_version']})   model {run['provider']}   k {run['k']}")
    print(f"Questions: {s['questions']}   ({sets})")
    for p in out["problems"]:
        print(f"  skipped, {p}")
    n_answers = s["questions"] - s["must_refuse"]
    print(f"Faithfulness       {s['faithfulness']}   ({n_answers} answer questions)")
    print(f"Answer relevance   {s['relevance']}")
    print(f"Context precision  {s['precision']}")
    print(f"Made-up claims in  {len(s['hallucinated'])} answers: {' '.join(s['hallucinated']) or '-'}")
    print(f"Wrong refusals     {' '.join(s['wrong_refusals']) or '-'}")
    print(f"Must refuse        {s['refused_ok']} of {s['must_refuse']} refused   missed: {' '.join(s['missed_refusals']) or '-'}")


def save(out: dict) -> list[str]:
    name = out["run"]["name"]
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / f"eval_{name}.json").write_text(json.dumps({k: out[k] for k in ("run", "summary", "scores")}, indent=1),
                                              encoding="utf-8")
    fmt = lambda v: "-" if v is None else str(v)
    lines = [f"# Eval report {name}", "", f"Prompt `{out['run']['template']}` ({out['run']['prompt_version']}), "
             f"model `{out['run']['provider']}`, k {out['run']['k']}.", "",
             "| metric | score |", "|---|---|"]
    lines += [f"| {m} | {fmt(out['summary'][m])} |" for m in ("faithfulness", "relevance", "precision")]
    lines += ["", "| id | set | faithfulness | relevance | precision | refusal ok | question |", "|---|---|---|---|---|---|---|"]
    lines += [f"| {r['id']} | {r['set']} | {fmt(r['faithfulness'])} | {fmt(r['relevance'])} | {fmt(r['precision'])} "
              f"| {'yes' if r['refusal_ok'] else 'NO'} | {r['question'][:70]} |" for r in out["scores"]]
    bad = [r for r in out["scores"] if r["unsupported"]]
    if bad:
        lines += ["", "## Made-up claims", ""] + [f"- {r['id']}: {c}" for r in bad for c in r["unsupported"]]
    (RESULTS / f"eval_{name}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    saved = [f"results/eval_{name}.json", f"results/eval_{name}.md"]
    if out["traces"] is not None:
        from rag.trace import write_traces
        write_traces(out["traces"], TRACES / f"{name}.jsonl")
        saved.append(f"traces/{name}.jsonl")
    return saved


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--template", type=Path, default=TEMPLATE)
    p.add_argument("--provider", default="noisy")
    p.add_argument("--k", type=int, default=3)
    p.add_argument("--name", default="v1")
    a = p.parse_args()
    out = run_suite(a.template, a.provider, a.k, a.name)
    print_report(out)
    saved = save(out)
    print("Saved " + ", ".join(saved))
    if out["traces"] is None:
        print("Traces: not written yet (Challenge C)")


if __name__ == "__main__":
    main()
