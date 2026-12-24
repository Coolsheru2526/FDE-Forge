"""Day 20. Given: do not edit. A pytest plug-in used only by scripts/check_harness.py.

When PLANT_EVAL_BUG is set (for example "H2"), it loads rag/evals.py with that one bug before
any test file is read. The file on disk is never changed.
"""
import importlib
import os
import sys
import types
from pathlib import Path

import pytest

from scripts.eval_bugs import BUGS, FILE


def pytest_configure(config):
    wanted = os.environ.get("PLANT_EVAL_BUG")
    if not wanted:
        return
    _, _, real, buggy = next(b for b in BUGS if b[0] == wanted)
    text = Path(FILE).read_text(encoding="utf-8").replace("\r\n", "\n")
    if text.count(real) != 1:
        raise pytest.UsageError(f"Cannot plant {wanted}: {FILE} was changed. Restore it with: git restore {FILE}")
    package = importlib.import_module("rag")
    module = types.ModuleType("rag.evals")
    module.__file__ = str(Path(FILE).resolve())
    module.__package__ = "rag"
    sys.modules["rag.evals"] = module
    exec(compile(text.replace(real, buggy), module.__file__, "exec"), module.__dict__)
    setattr(package, "evals", module)
