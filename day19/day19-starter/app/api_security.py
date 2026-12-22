"""Day 10 challenges: who may call the API, and how often.

R2 Key: every call except /health must send a valid key in the X-API-Key header.
R3 Limit: each key may make at most RATE_LIMIT calls in any RATE_WINDOW seconds.
"""
from __future__ import annotations

import math
import os
import secrets
import time

from fastapi import HTTPException, Security
from fastapi.security import APIKeyHeader

from app.settings import read_env_file

KEY_HEADER = "X-API-Key"
KEYS_NAME = "STORE_API_KEYS"
RATE_LIMIT = 10
RATE_WINDOW = 60

# Given. Tells FastAPI (and the Swagger page) to read the key from the X-API-Key header.
# auto_error=False: a missing key gives None, so YOUR code decides the reply.
api_key_header = APIKeyHeader(name=KEY_HEADER, auto_error=False)


def allowed_keys(env_file: str = ".env") -> list[str]:
    """Given. The keys that may call the API.

    STORE_API_KEYS in the environment, else in .env. Several keys are separated by commas.
    Read on every call, so a changed .env works without a restart.
    """
    raw = os.environ.get(KEYS_NAME, "").strip() or read_env_file(env_file).get(KEYS_NAME, "")
    return [k.strip() for k in raw.split(",") if k.strip()]


# ---------- Challenge 1 ----------

def require_api_key(key: str | None = Security(api_key_header)) -> str:
    """K1. R2 Key: let the call through only with a valid key. Return the key.

    - key is None or empty:            raise HTTPException 401,
                                       detail "Missing API key. Send it in the X-API-Key header."
    - key is not in allowed_keys():    raise HTTPException 403, detail "API key not valid."
      Compare with secrets.compare_digest, one allowed key at a time.
    - Never put the key that was sent into a detail message or a print.
    """
    if not key:
        raise HTTPException(status_code=401, detail="Missing API key. Send it in the X-API-Key header.")
    if not any(secrets.compare_digest(key, good) for good in allowed_keys()):
        raise HTTPException(status_code=403, detail="API key not valid.")
    return key


# ---------- Challenge 3 ----------

class RateLimiter:
    """Counts calls per key in a sliding window of window_seconds."""

    def __init__(self, limit: int = RATE_LIMIT, window_seconds: int = RATE_WINDOW, clock=time.monotonic):
        """Given. clock() returns the time in seconds. Tests pass a fake clock."""
        self.limit = limit
        self.window = window_seconds
        self.clock = clock
        self.calls: dict[str, list[float]] = {}

    def allow(self, key: str) -> tuple[bool, int]:
        """R1. R3 Limit: may this key make one more call now? Return (allowed, retry_after).

        1. now = self.clock()
        2. Keep only this key's call times that are newer than now - self.window
           (a time exactly window seconds old no longer counts).
        3. Fewer than self.limit left: record now for this key, return (True, 0).
        4. Otherwise do NOT record it. retry_after = seconds until the oldest kept call leaves
           the window, rounded UP to a whole number, at least 1. Return (False, retry_after).
        """
        now = self.clock()
        recent = [t for t in self.calls.get(key, []) if t > now - self.window]
        if len(recent) < self.limit:
            recent.append(now)
            self.calls[key] = recent
            return True, 0
        self.calls[key] = recent
        return False, max(1, math.ceil(recent[0] + self.window - now))


LIMITER = RateLimiter()


def rate_limit(key: str | None = Security(api_key_header)) -> None:
    """R2. R3 Limit, as a dependency. Use LIMITER.allow(key).

    Not allowed: raise HTTPException 429, detail "Too many calls. Try again in N seconds.",
    and the header Retry-After: N (N = retry_after, as text).
    """
    allowed, retry_after = LIMITER.allow(key or "")
    if not allowed:
        raise HTTPException(status_code=429, detail=f"Too many calls. Try again in {retry_after} seconds.",
                            headers={"Retry-After": str(retry_after)})
