"""Day 18. Given: do not edit. Ask the client's 6 capstone questions through POST /v2/ask.

  python -m scripts.capstone_check

Runs the API inside this process (no server needed) with a made-up key.
Update the store with the new SOP first:  python -m scripts.build_store --update data/incoming/sop_store_operations_v4.3.txt
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

QUESTIONS = Path("eval/capstone_questions.json")


def check(item: dict, body: dict) -> bool:
    if item["refused"]:
        return body["refused"] is True and body["sources"] == []
    text = body["answer"].lower()
    return (body["refused"] is False and all(w.lower() in text for w in item["must_contain"])
            and any(item["source_has"] in s for s in body["sources"]))


def main() -> None:
    os.environ["STORE_API_KEYS"] = "capstone-check"
    from fastapi.testclient import TestClient

    from app.api import app
    passed = 0
    with TestClient(app, headers={"X-API-Key": "capstone-check"}) as client:
        for item in json.loads(QUESTIONS.read_text(encoding="utf-8"))["questions"]:
            r = client.post("/v2/ask", json={"question": item["question"]})
            if r.status_code != 200:
                print(f"FAIL  {item['id']}  HTTP {r.status_code}: {r.text[:120]}")
                continue
            body = r.json()
            ok = check(item, body)
            passed += ok
            print(f"{'PASS' if ok else 'FAIL'}  {item['id']}  {item['question']}")
            print(f"      answer:  {body['answer'][:160]}")
            print(f"      sources: {body['sources']}")
    print(f"Capstone check: {passed} of 6 passed")
    sys.exit(0 if passed == 6 else 1)


if __name__ == "__main__":
    main()
