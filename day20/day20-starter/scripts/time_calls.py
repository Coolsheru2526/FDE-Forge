"""Day 10 Challenge C. Given: do not edit.

Sends 5 calls at the same moment to each /wait endpoint of app/slow_demo.py and prints the time.
No server needed: the calls go straight into the app, inside this one Python process.
Run:  python -m scripts.time_calls
"""
from __future__ import annotations

import asyncio
import time

import httpx

from app.slow_demo import demo

CALLS = 5


async def time_endpoint(path: str, calls: int = CALLS) -> float:
    """Send `calls` requests to path at the same moment. Return the seconds until all have answered."""
    transport = httpx.ASGITransport(app=demo)
    async with httpx.AsyncClient(transport=transport, base_url="http://demo") as client:
        t0 = time.perf_counter()
        replies = await asyncio.gather(*(client.get(path) for _ in range(calls)))
        seconds = time.perf_counter() - t0
    assert all(r.status_code == 200 for r in replies)
    return seconds


def main() -> None:
    print(f"{CALLS} calls at the same moment, each waits 1 second:")
    for path in ["/wait/sync", "/wait/async", "/wait/blocking"]:
        seconds = asyncio.run(time_endpoint(path))
        print(f"  {path:<16} {seconds:4.1f} s")


if __name__ == "__main__":
    main()
