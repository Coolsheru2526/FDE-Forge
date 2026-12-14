"""Day 10 Challenge C: what "async" changes when 5 managers call at once.

Each endpoint waits 1 second, like a call to a model or a database.
Run:  python -m scripts.time_calls
"""
from __future__ import annotations

import asyncio
import time

from fastapi import FastAPI

WAIT_SECONDS = 1.0
demo = FastAPI(title="Async demo")


@demo.get("/wait/sync")
def wait_sync() -> dict:
    """Given. A normal def: FastAPI runs it in a worker thread, so 5 calls can wait together."""
    time.sleep(WAIT_SECONDS)
    return {"waited": WAIT_SECONDS}


@demo.get("/wait/async")
async def wait_async() -> dict:
    """Given. async def + await: while this call waits, the server serves other calls."""
    await asyncio.sleep(WAIT_SECONDS)
    return {"waited": WAIT_SECONDS}


@demo.get("/wait/blocking")
async def wait_blocking() -> dict:
    """C1. This one is broken: 5 calls at once take 5 seconds, not 1.

    It is async def, but time.sleep() does not await. It holds the one event loop,
    so no other call can run until it finishes.
    Fix it with the smallest change, so 5 calls at once take about 1 second.
    Keep the path, keep async def, and keep waiting WAIT_SECONDS.
    """
    await asyncio.sleep(WAIT_SECONDS)
    return {"waited": WAIT_SECONDS}
