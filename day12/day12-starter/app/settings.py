"""Guided lab B: read secrets from the environment or a .env file, never from code.

.env lives only on your laptop. It is listed in .gitignore, so git never commits it.
.env.example is committed. It shows the names, with no values.
"""
from __future__ import annotations

import os
from pathlib import Path

KEY_NAMES = {"anthropic": "ANTHROPIC_API_KEY", "gemini": "GEMINI_API_KEY"}


def read_env_file(path: str | Path) -> dict[str, str]:
    """B2a. Read a .env file into a dict.

    Each useful line looks like NAME=value. Skip blank lines and lines starting with #.
    Strip spaces around the name and the value. Remove one pair of quotes around the value.
    Split at the FIRST "=" only (values may contain "=").
    File does not exist -> return {}.
    """
    path = Path(path)
    if not path.exists():
        return {}
    values = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        name, value = line.split("=", 1)
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        values[name.strip()] = value
    return values


def get_api_key(provider: str, env_file: str | Path = ".env") -> str:
    """B2b. Return the API key for "anthropic" or "gemini".

    1. Unknown provider -> raise ValueError.
    2. name = KEY_NAMES[provider].
    3. If os.environ has a non-empty value for name (after strip), use it.
    4. Otherwise use read_env_file(env_file).get(name, "").
    5. Still empty -> raise RuntimeError naming the variable and saying "Copy .env.example to .env".
       Never put a key value in an error message.
    """
    if provider not in KEY_NAMES:
        raise ValueError(f"Unknown provider: {provider}")
    name = KEY_NAMES[provider]
    value = os.environ.get(name, "").strip()
    if not value:
        value = read_env_file(env_file).get(name, "").strip()
    if not value:
        raise RuntimeError(f"{name} is not set. Copy .env.example to .env and add your key.")
    return value
