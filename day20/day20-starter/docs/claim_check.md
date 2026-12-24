# Claim check: README.md

Copilot wrote the first README. Before it ships, every statement is checked against the code or a real run.
One row per statement. Check at least 10 statements, including every one about the API.

| # | Statement in the README (short) | True or false? | How I checked (file and line, or command and output) | Fixed text |
|---|---|---|---|---|
| 1 | Data is loaded from data/curated/rossmann.db | False | `python -m scripts.check_docs`: path does not exist. `src/dashboard_data.py` load_kept() reads the two CSV files | Read from data/raw/train_eda.csv and store_eda.csv by load_kept() |
| 2 | 62 stores and 48,115 open store-days, 1 Jan 2013 to 31 Jul 2015 | True | `python -m scripts.call_api /health` gives stores 62, rows 48115; dates from `app/api_logic.py` FIRST_DAY, LAST_DAY | same |
| 3 | Closed days and 0-sales days are left out | True | `src/eda.py` apply_exclusions keeps Open == 1 and Sales > 0 | same |
| 4 | python -m scripts.seed_data rebuilds the data | False | `python -m scripts.check_docs`: module does not exist | Line removed |
| 5 | Every endpoint, including /health, needs X-API-Key | False | `app/api.py`: /health has no dependencies=PROTECTED; `call_api /health --key ""` gives 200 | Every endpoint except /health needs the key |
| 6 | API keys are kept in config/app_config.json | False | `app/api_security.py` allowed_keys() reads STORE_API_KEYS from the environment or .env | Keys are in .env, line STORE_API_KEYS= |
| 7 | 100 calls per minute; call 101 gets 429 | False | `app/api_security.py` RATE_LIMIT = 10, RATE_WINDOW = 60; `call_api /store/1/kpis --times 12` gives 429 on call 11 | 10 calls in any 60 seconds; call 11 gets 429 |
| 8 | /store/{id}/kpis returns total sales for the dates | False | `app/api_logic.py` store_kpis uses kpi_tiles: "Sales per day" = average per row | Average sales per open day |
| 9 | /store/{id}/days returns every day, including closed days | False | `call_api "/store/1/days?start=2015-07-01&end=2015-07-07"` gives count 6; 5 July (Sunday) is missing | Open days only; closed days not listed |
| 10 | /store/{id}/days accepts at most 31 days | True | `app/api.py` MAX_DAYS = 31; 2015-06-30 to 2015-07-31 gives 422 | same |
| 11 | Run the unit tests with python -m pytest tests/unit | False | `python -m scripts.check_docs`: path tests/unit does not exist | python -m pytest -q |
| 12 | A store not in the data gets 404 | True | `call_api /store/7/kpis` gives 404 Store 7 not found | same |

Write "same" in Fixed text when the statement was true.
