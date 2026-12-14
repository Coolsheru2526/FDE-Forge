# Copilot instructions for the Day 11 starter repo

- Python 3.11 or newer. Use only the standard library, pandas, numpy, pydantic, plotly, streamlit, chainlit,
  fastapi, uvicorn, httpx, pytest and pytest-cov. Do not add new libraries.
- The data is data/raw/train_eda.csv and data/raw/store_eda.csv, loaded with src.dashboard_data.load_kept(). Real columns only:
  Store, DayOfWeek, Date, Sales, Customers, Open, Promo, StateHoliday, SchoolHoliday,
  StoreType, Assortment, CompetitionDistance, CompetitionOpenSinceMonth, CompetitionOpenSinceYear,
  Promo2, Promo2SinceWeek, Promo2SinceYear, PromoInterval. Never invent a column.
- Layers: the screens (app/dashboard.py, app/chat.py) -> the API (app/api.py) -> plain functions
  (app/api_logic.py, src/dashboard_data.py, app/answer.py).
- Never write a finding as a cause. Never write an API key, token or password in code, config, docs or tests.

## Today we write tests and docs. We do not change behaviour.
- A test must fail when the code is wrong. Every test asserts exact values: rows, reasons, status codes, numbers.
- Never write a test that only checks "is not None", "> 0", ">= 1", a type, or that a column exists.
- Build tiny tables by hand inside the test. Do not read the big CSV files in a new test.
- To call the API in a test, use the client fixture (valid key) or the anon fixture (no key) from tests/conftest.py.
- Never change code to make a test pass. If a test fails on the real code, the test is wrong, or tell me.

## Files you may change today
- tests/test_validate_edges.py, tests/test_store_days.py, and new test files you are asked to create
- .github/workflows/tests.yml, .github/skills/
- README.md and everything in docs/
- Docstrings only in app/api.py, app/api_logic.py, src/sql_runner.py
- src/validate.py and sql/ only when a skill task asks for it

## Never modify (UAT-locked: scripts/check_locked.py fails if you do)
- The client's tests: every other file in tests/, and tests/conftest.py
- src/report.py: promo_uplift() is UAT-LOCKED
- scripts/check_*.py, scripts/plant_bug.py, scripts/planted_bugs.py, config/locked_files.json
- Anything in data/, eval/ or prompts/

## When you change code
- Change only the file and function named in the prompt.
- Explain each change in one line.
