"""The app package. This file holds one fix; you do not need to change it.

Chainlit switches asyncio to its pure-Python tasks (the nest_asyncio package).
On Python 3.14 that breaks asyncio.current_task(), and the chat page fails with
"NoEventLoopError". The lines below point current_task at the pure-Python
version as well. They do nothing on Python 3.13 or older, or outside Chainlit.
"""
import asyncio
import sys

if sys.version_info >= (3, 14) and asyncio.Task is asyncio.tasks._PyTask:
    asyncio.current_task = asyncio.tasks.current_task = asyncio.tasks._py_current_task
