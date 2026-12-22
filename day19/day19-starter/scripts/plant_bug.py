"""Day 11. Given: do not edit. A pytest plug-in used only by scripts/check_tests.py.

When the PLANT_BUG environment variable is set (for example "validate:V2"), it loads the
module with that one bug before any test file is read. The files on disk are never changed.
"""
import importlib
import os
import sys
import types
from pathlib import Path

import pytest

from scripts.planted_bugs import TARGETS


def pytest_configure(config):
    wanted = os.environ.get("PLANT_BUG")
    if not wanted:
        return
    target, bug_id = wanted.split(":")
    _, _, path, real, buggy = next(b for b in TARGETS[target]["bugs"] if b[0] == bug_id)
    text = Path(path).read_text(encoding="utf-8").replace("\r\n", "\n")
    if text.count(real) != 1:
        raise pytest.UsageError(f"Cannot plant {bug_id}: {path} was changed. Restore it with: git restore {path}")
    name = path[:-3].replace("/", ".")
    parent, _, child = name.rpartition(".")
    package = importlib.import_module(parent)
    module = types.ModuleType(name)
    module.__file__ = str(Path(path).resolve())
    module.__package__ = parent
    sys.modules[name] = module
    exec(compile(text.replace(real, buggy), module.__file__, "exec"), module.__dict__)
    setattr(package, child, module)
