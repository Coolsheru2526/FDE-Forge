"""Day 10. Given: do not edit. Call the running API from the terminal and print the reply.

Start the API first, in another terminal:   python -m uvicorn app.api:app --reload
Examples:
  python -m scripts.call_api /health
  python -m scripts.call_api /store/1/kpis
  python -m scripts.call_api "/store/1/kpis?start=2015-07-01&end=2015-07-31"
  python -m scripts.call_api /ask --question "Can I put on a promotion on a bank holiday?"
  python -m scripts.call_api /store/1/kpis --key wrong-key
  python -m scripts.call_api /store/1/kpis --times 12
With --question it sends POST and the body {"question": ...}. Without it, GET.
The key comes from STORE_API_KEY in .env, unless you pass --key ("" sends no key).
"""
from __future__ import annotations

import argparse
import json

import httpx

from app.api_client import StoreApi

NAMES = {200: "OK", 401: "Unauthorized", 403: "Forbidden", 404: "Not Found",
         422: "Unprocessable Content", 429: "Too Many Requests", 500: "Internal Server Error"}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("path", help="For example /health or /store/1/kpis")
    p.add_argument("--question", default=None, help="Send POST with this question")
    p.add_argument("--key", default=None, help="Send this key instead of STORE_API_KEY")
    p.add_argument("--times", type=int, default=1, help="Send the same call this many times")
    args = p.parse_args()
    api = StoreApi.from_env()
    key = api.api_key if args.key is None else args.key
    headers = {"X-API-Key": key} if key else {}
    method = "POST" if args.question is not None else "GET"
    body = {"question": args.question} if args.question is not None else None
    with httpx.Client(timeout=10) as http:
        for n in range(1, args.times + 1):
            try:
                r = http.request(method, api.base_url + args.path, headers=headers, json=body)
            except httpx.TransportError:
                raise SystemExit(f"The API is not running at {api.base_url}. "
                                 "Start it with: python -m uvicorn app.api:app --reload") from None
            wait = f"  (Retry-After: {r.headers['retry-after']})" if "retry-after" in r.headers else ""
            if args.times > 1:
                print(f"call {n}: {r.status_code} {NAMES.get(r.status_code, r.reason_phrase)}{wait}")
            else:
                print(f"{method} {args.path} -> {r.status_code} {NAMES.get(r.status_code, r.reason_phrase)}{wait}")
                print(json.dumps(r.json(), indent=2))


if __name__ == "__main__":
    main()
