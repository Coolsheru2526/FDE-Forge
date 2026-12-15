"""Day 11. Given: do not edit. Check the docs against the code.

  python -m scripts.check_docs

Three checks:
  1. Docstrings: every function in the files below has one (at least 20 characters).
  2. Data dictionary: docs/data_dictionary.md has one row per real column, the right type word,
     and no invented columns.
  3. README.md: every file or folder path in `back quotes` exists, every "python -m" command
     names a module that exists, and it is no longer marked DRAFT.
"""
from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

import pandas as pd

DOC_FILES = ["app/api.py", "app/api_logic.py", "src/sql_runner.py"]
DICTIONARY = Path("docs/data_dictionary.md")
README = Path("README.md")
TYPE_WORDS = {"whole number", "decimal number", "text", "date"}


def missing_docstrings() -> list[str]:
    """Functions in DOC_FILES with no docstring, or one shorter than 20 characters."""
    out = []
    for name in DOC_FILES:
        tree = ast.parse(Path(name).read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                doc = ast.get_docstring(node) or ""
                if len(doc.strip()) < 20:
                    out.append(f"{name}: {node.name}")
    return out


def type_word(series: pd.Series) -> str:
    """The plain type word the dictionary must use for one column."""
    if pd.api.types.is_datetime64_any_dtype(series):
        return "date"
    if pd.api.types.is_bool_dtype(series) or pd.api.types.is_integer_dtype(series):
        return "whole number"
    if pd.api.types.is_float_dtype(series):
        return "decimal number"
    return "text"


def dictionary_rows() -> dict[str, list[str]]:
    """Rows of the first markdown table in docs/data_dictionary.md: {column: [other cells]}."""
    rows = {}
    if not DICTIONARY.exists():
        return rows
    for line in DICTIONARY.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2 or set(cells[0]) <= set("-: ") or cells[0].lower() == "column":
            continue
        if line.strip().startswith("|"):
            rows[cells[0].strip("`")] = cells[1:]
    return rows


def dictionary_problems(df: pd.DataFrame) -> list[str]:
    """What is wrong with the data dictionary, compared with the real table df."""
    rows = dictionary_rows()
    if not rows:
        return [f"{DICTIONARY} has no table rows yet"]
    problems = [f"missing column: {c}" for c in df.columns if c not in rows]
    problems += [f"invented column (not in the data): {c}" for c in rows if c not in df.columns]
    for col, cells in rows.items():
        if col in df.columns:
            given = cells[0].strip("`").lower() if cells else ""
            want = type_word(df[col])
            if given != want:
                problems.append(f"wrong type for {col}: '{given}', the data says '{want}'")
            if len(cells) < 2 or len(cells[1]) < 10:
                problems.append(f"no meaning written for {col}")
    return problems


def readme_problems() -> list[str]:
    """Paths and commands in README.md that do not exist."""
    if not README.exists():
        return ["README.md does not exist"]
    text = README.read_text(encoding="utf-8")
    problems = []
    if "DRAFT" in text:
        problems.append("README.md is still marked DRAFT")
    for module in sorted(set(re.findall(r"python -m ([A-Za-z_][\w.]*)", text))):
        top = module.split(".")[0]
        if top in {"pytest", "pip", "venv", "uvicorn", "chainlit", "streamlit"}:
            continue
        if not (Path(*module.split(".")).with_suffix(".py").exists()):
            problems.append(f"command names a module that does not exist: python -m {module}")
    for quoted in sorted(set(re.findall(r"`([^`\s]+)`", text))):
        looks_like_path = "/" in quoted or re.search(r"\.(py|md|csv|json|sql|txt|yml|ini|db)$", quoted)
        if looks_like_path and not quoted.startswith(("http", "/", "-")) and "{" not in quoted:
            clean = quoted.rstrip("/").split(":")[0]
            if not Path(clean).exists():
                problems.append(f"path does not exist: {quoted}")
    return problems


def main() -> None:
    from src.dashboard_data import load_kept
    df = load_kept()
    sections = [("Docstrings", missing_docstrings()),
                ("Data dictionary", dictionary_problems(df)),
                ("README.md", readme_problems())]
    total = 0
    for title, problems in sections:
        print(f"{title}: {'OK' if not problems else str(len(problems)) + ' problem(s)'}")
        for p in problems:
            print(f"  - {p}")
        total += len(problems)
    print(f"Doc problems: {total}")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
