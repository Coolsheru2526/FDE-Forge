# Copilot instructions for the Day 12 starter repo

- Python 3.11 or newer. Use only the standard library, pandas, numpy, pydantic, plotly, streamlit, chainlit,
  fastapi, uvicorn, httpx, pytest and pytest-cov. Do not add new libraries.
- The data is data/raw/train_eda.csv and data/raw/store_eda.csv, loaded with src.dashboard_data.load_kept(). Real columns only:
  Store, DayOfWeek, Date, Sales, Customers, Open, Promo, StateHoliday, SchoolHoliday,
  StoreType, Assortment, CompetitionDistance, CompetitionOpenSinceMonth, CompetitionOpenSinceYear,
  Promo2, Promo2SinceWeek, Promo2SinceYear, PromoInterval. Never invent a column.
- Layers: the screens (app/dashboard.py, app/chat.py) -> the API (app/api.py) -> plain functions
  (app/api_logic.py, src/dashboard_data.py, app/answer.py).
- Never write a finding as a cause. Never write an API key, token or password in code, config, docs or tests.

## Today we join the parts into one flow
- Screens never import the assistant code. They ask questions through the API, with app/api_client.py.
  The dashboard's tiles and charts still read the data directly (Day 9). Do not move them today.
- Every answer that leaves the API has a source, or it is a refusal.
- Never change a client test to make it pass. Never lower min_score in config/flow.json without a written reason.

## Files you may change today
- app/flow.py and app/smoke.py (today's files)
- The /ask, /ask/trace and /health/parts endpoints in app/api.py
- app/dashboard.py, only the B3 blocks
- tests/test_end_to_end.py (new), README.md and everything in docs/
- show_and_tell/, results/insight_pack.md, results/promo_writeup.md
- .github/copilot-instructions.md

## Never modify (UAT-locked: scripts/check_locked.py fails if you do)
- The client's tests: every file in tests/ except tests/test_end_to_end.py, and tests/conftest.py
- src/report.py: promo_uplift() is UAT-LOCKED
- scripts/check_*.py (check_done.py too), scripts/plant_bug.py, scripts/planted_bugs.py, config/locked_files.json
- Anything in data/, eval/ or prompts/

## When you change code
- Change only the file and function named in the prompt.
- Explain each change in one line.
