"""Day 10 capstone: the screens call the API, not our Python functions.

The chat window uses StoreApi. It knows only the API's address and a key.
It does not import pandas, the data or the assistant code.
"""
from __future__ import annotations

import os

import httpx

from app.settings import read_env_file

DEFAULT_URL = "http://127.0.0.1:8000"


class ApiError(Exception):
    """Given. The API said no, or could not be reached. status 0 = not reachable."""

    def __init__(self, status: int, detail: str):
        super().__init__(f"{status}: {detail}")
        self.status = status
        self.detail = detail


class StoreApi:
    """Given: __init__, health and _call. You write kpis (U1) and ask (U2)."""

    def __init__(self, base_url: str = DEFAULT_URL, api_key: str = "", http: httpx.Client | None = None):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.http = http or httpx.Client(timeout=10)

    @classmethod
    def from_env(cls, env_file: str = ".env") -> "StoreApi":
        """Given. STORE_API_URL and STORE_API_KEY from the environment, else from .env."""
        env = read_env_file(env_file)
        url = os.environ.get("STORE_API_URL") or env.get("STORE_API_URL") or DEFAULT_URL
        key = os.environ.get("STORE_API_KEY") or env.get("STORE_API_KEY", "")
        return cls(url, key)

    def _call(self, method: str, path: str, **kwargs) -> dict:
        """Given. Send one request with the key in the X-API-Key header. Return the JSON reply.

        Any status other than 200 -> raise ApiError(status, detail from the reply).
        Server not reachable -> raise ApiError(0, "The store API is not reachable at <url>.").
        """
        try:
            reply = self.http.request(method, self.base_url + path,
                                      headers={"X-API-Key": self.api_key}, **kwargs)
        except httpx.TransportError:
            raise ApiError(0, f"The store API is not reachable at {self.base_url}.") from None
        if reply.status_code != 200:
            try:
                detail = reply.json().get("detail", reply.text)
            except ValueError:
                detail = reply.text
            raise ApiError(reply.status_code, str(detail))
        return reply.json()

    def health(self) -> dict:
        """Given. GET /health."""
        return self._call("GET", "/health")

    def kpis(self, store_id: int, start: str = "2015-01-01", end: str = "2015-07-31") -> dict:
        """U1. GET /store/{store_id}/kpis with start and end as query parameters. Return the JSON dict."""
        return self._call("GET", f"/store/{store_id}/kpis", params={"start": start, "end": end})

    def ask(self, question: str) -> dict:
        """U2. POST /ask with the JSON body {"question": question}. Return the JSON dict."""
        return self._call("POST", "/ask", json={"question": question})

    def parts(self) -> dict:
        """Given (Day 12). GET /health/parts: is every part of the flow ready?"""
        return self._call("GET", "/health/parts")

    def ask_trace(self, question: str) -> dict:
        """Given (Day 12). POST /ask/trace: the answer and what happened on the way."""
        return self._call("POST", "/ask/trace", json={"question": question})


def reply_text(api: StoreApi, question: str) -> str:
    """U3. The text the chat window shows for one question, using only the API.

    - api.ask(question) works: the answer; if sources is not empty, then a blank line,
      "Sources: " and the sources joined with "; ".   (Same look as Day 9 format_reply.)
    - ApiError with status 0:   "The store API is not running. Start it with: python -m uvicorn app.api:app"
    - ApiError with status 401 or 403: "The chat has no valid API key. Check STORE_API_KEY in .env."
    - ApiError with status 429: "Too many questions in a minute. " + the error's detail
    - ApiError with status 422: "Please type a question of 3 to 500 characters."
    - Any other ApiError:       "Sorry, the store API failed. Please ask again."
    """
    try:
        out = api.ask(question)
    except ApiError as err:
        if err.status == 0:
            return "The store API is not running. Start it with: python -m uvicorn app.api:app"
        if err.status in (401, 403):
            return "The chat has no valid API key. Check STORE_API_KEY in .env."
        if err.status == 429:
            return "Too many questions in a minute. " + err.detail
        if err.status == 422:
            return "Please type a question of 3 to 500 characters."
        return "Sorry, the store API failed. Please ask again."
    text = out["answer"]
    if out["sources"]:
        text += "\n\nSources: " + "; ".join(out["sources"])
    return text
