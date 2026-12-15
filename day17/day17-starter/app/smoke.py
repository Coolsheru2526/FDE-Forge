"""Day 12: the smoke test. Six quick checks of the whole running flow, before any demo.

Start the API first:      python -m uvicorn app.api:app
Then, in a second terminal: python -m app.smoke
It uses STORE_API_URL and STORE_API_KEY from .env, like the chat window.
"""
from __future__ import annotations

import sys

from app.api_client import ApiError, StoreApi

ANSWERABLE = "Can I put on a promotion on a bank holiday?"
OUT_OF_SCOPE = "What is Rossmann's share price today?"


def smoke(api: StoreApi) -> list[tuple[str, bool, str]]:
    """B4. Run 6 checks through the API. Return one (name, passed, detail) per check, in this order.

      "health"     api.health() works.               detail "62 stores, 48,115 rows"
      "parts"      api.parts()["status"] is "ok".     detail "all parts ok", or the names of the parts
                                                      that are not ok, joined with ", "
      "kpis"       api.kpis(1)["sales_per_day"] is 4527.          detail "store 1: 4527 a day"
      "answer"     api.ask(ANSWERABLE) is not refused and has at least 1 source.  detail: its first source
      "refusal"    api.ask(OUT_OF_SCOPE) is refused.               detail "refused"
      "wrong key"  the same server, key "wrong-key": api.kpis(1) gives ApiError 403.  detail "403"
    Any ApiError in a check: that check fails, detail "error <status>: <detail>". Never stop early.
    For "wrong key" build StoreApi(api.base_url, "wrong-key", http=api.http).
    For a check that does not pass for another reason, the detail says what came back instead.
    """
    results = []

    def run(name, check):
        try:
            passed, detail = check()
        except ApiError as err:
            passed, detail = False, f"error {err.status}: {err.detail}"
        results.append((name, passed, detail))

    def health():
        h = api.health()
        return True, f"{h['stores']:,} stores, {h['rows']:,} rows"

    def parts():
        p = api.parts()
        bad = [name for name, part in p["parts"].items() if not part["ok"]]
        return p["status"] == "ok", ", ".join(bad) or "all parts ok"

    def kpis():
        spd = api.kpis(1)["sales_per_day"]
        return spd == 4527, f"store 1: {spd} a day"

    def answer():
        out = api.ask(ANSWERABLE)
        ok = not out["refused"] and len(out["sources"]) > 0
        return ok, out["sources"][0] if out["sources"] else "refused or no source"

    def refusal():
        out = api.ask(OUT_OF_SCOPE)
        return out["refused"], "refused" if out["refused"] else "answered: " + out["answer"]

    def wrong_key():
        try:
            StoreApi(api.base_url, "wrong-key", http=api.http).kpis(1)
        except ApiError as err:
            return err.status == 403, str(err.status)
        return False, "200: a wrong key got in"

    for name, check in [("health", health), ("parts", parts), ("kpis", kpis),
                        ("answer", answer), ("refusal", refusal), ("wrong key", wrong_key)]:
        run(name, check)
    return results


def main() -> None:
    """Given. Print one line per check and the total. Exit code 1 if any check fails."""
    results = smoke(StoreApi.from_env())
    for name, passed, detail in results:
        print(f"{'PASS' if passed else 'FAIL'}  {name:<10} {detail}")
    passed = sum(ok for _, ok, _ in results)
    print(f"Smoke test: {passed} of {len(results)} passed")
    sys.exit(0 if passed == len(results) else 1)


if __name__ == "__main__":
    main()
