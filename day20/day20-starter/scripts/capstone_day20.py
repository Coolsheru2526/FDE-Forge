"""Day 20. Given: do not edit. Capstone check: eval report v1 exists, and every live answer leaves a trace.

  python -m scripts.capstone_day20

Asks the client's 6 capstone questions through POST /v2/ask (in this process, no server, made-up key),
with the noisy model, writing traces to traces/capstone.jsonl. Then reads the traces back.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

QUESTIONS = Path("eval/capstone_questions.json")
TRACES = Path("traces/capstone.jsonl")
REPORT = Path("results/eval_v1.md")
NEEDED = ("question", "prompt_version", "evidence", "answer", "scores", "unsupported", "shown", "ms")


def main() -> None:
    os.environ["STORE_API_KEYS"] = "capstone-check"
    os.environ["RAG_PROVIDER"] = "noisy"
    os.environ["TRACE_FILE"] = str(TRACES)
    TRACES.unlink(missing_ok=True)
    from fastapi.testclient import TestClient

    from app.api import app
    ok = True
    print(f"Eval report v1: {'found' if REPORT.exists() else 'MISSING (run python -m scripts.eval_run)'}  {REPORT.as_posix()}")
    ok &= REPORT.exists()
    items = json.loads(QUESTIONS.read_text(encoding="utf-8"))["questions"]
    with TestClient(app, headers={"X-API-Key": "capstone-check"}) as client:
        for item in items:
            client.post("/v2/ask", json={"question": item["question"]})
    traces = [json.loads(l) for l in TRACES.read_text(encoding="utf-8").splitlines()] if TRACES.exists() else []
    print(f"Answers: {len(items)}   traces written: {len(traces)}   ({TRACES.as_posix()})")
    for item, t in zip(items, traces):
        missing = [k for k in NEEDED if k not in t]
        s = t.get("scores", {})
        flag = "MISSING " + ", ".join(missing) if missing else ("made-up claim" if t.get("unsupported") else "ok")
        print(f"  {item['id']}  faithfulness {s.get('faithfulness')}  relevance {s.get('relevance')}  {flag}")
        ok &= not missing
    ok &= len(traces) == len(items)
    print("CAPSTONE: PASS" if ok else "CAPSTONE: FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
