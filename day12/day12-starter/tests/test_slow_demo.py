"""Day 10 Challenge C: async. The client's acceptance test. Do not change."""
import asyncio
import inspect

from app.slow_demo import wait_blocking
from scripts.time_calls import time_endpoint


def test_c1_five_calls_take_about_one_second():
    assert inspect.iscoroutinefunction(wait_blocking), "keep async def"
    seconds = asyncio.run(time_endpoint("/wait/blocking", calls=5))
    assert seconds < 2.5, f"5 calls took {seconds:.1f} s: something still blocks the event loop"
