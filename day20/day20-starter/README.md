# Rossmann Store Insight Copilot

Checked against the code on Day 11 (every statement: refer `docs/claim_check.md`).

## What it does
- Shows store managers their key numbers on a dashboard (`app/dashboard.py`).
- Answers questions about store rules from the store documents in `data/docs/`, with sources (`app/chat.py`).
- Gives other apps the same numbers and answers through a web API (`app/api.py`).

## The data
- The data is read from `data/raw/train_eda.csv` and `data/raw/store_eda.csv` by `load_kept()` in `src/dashboard_data.py`.
- It covers 62 stores and 48,115 open store-days, from 1 Jan 2013 to 31 Jul 2015.
- Closed days and days with 0 sales are left out of every number.
- Every column is described in `docs/data_dictionary.md`.

## Set up
```
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```
Copy `.env.example` to `.env`. Put one key you make up on both lines `STORE_API_KEYS=` and `STORE_API_KEY=`.

## Run it
- The API: `python -m uvicorn app.api:app --reload`, then open http://127.0.0.1:8000/docs
- The chat window: `python -m chainlit run app/chat.py --port 8001`
- The dashboard: `python -m streamlit run app/dashboard.py`

## Run the whole flow
Three terminals, all in the repo folder, with `.venv` active:
1. The API first: `python -m uvicorn app.api:app`
2. The smoke test: `python -m app.smoke`. It must say `Smoke test: 6 of 6 passed`.
3. The dashboard: `python -m streamlit run app/dashboard.py`. Its sidebar must say `API: up`.
4. The chat window: `python -m chainlit run app/chat.py --port 8001`

The dashboard and the chat window ask questions only through the API. If the API is not running,
they say so and show the command to start it.

## The API
- Every endpoint except `/health` needs the `X-API-Key` header. `/health` is open.
- The keys the API accepts are in `.env`, on the line `STORE_API_KEYS=` (several keys separated by commas).
- Each key may make 10 calls in any 60 seconds. Call 11 gets status 429 and a Retry-After header.
- `GET /store/{id}/kpis` returns average sales per open day, customers per day, sales per customer,
  open store-days and the change vs the same month last year.
- `GET /store/{id}/days` lists the open days only, oldest first. Closed days are not listed.
- `GET /store/{id}/days` accepts at most 31 days per call.
- `POST /ask` answers a question from the store documents and lists its sources.
  If the best search score is below `min_score` in `config/flow.json`, it refuses without calling the model.
  An answer with no source is turned into a refusal.
- `POST /ask/trace` gives the same answer, plus the search score, the 3 paragraphs and whether the model was called.
- `GET /health/parts` says if the data, search, prompt, model and keys are ready. It needs a key.
- A store that is not in the data gets status 404.

## Tests
- Run every test with `python -m pytest -q`. With coverage: `python -m pytest -q --cov --cov-report=term-missing`.
- The client's acceptance tests are in `tests/`. Do not change them: `python -m scripts.check_locked` fails if you do.
- `src/report.py` holds `promo_uplift()`, which is UAT-locked.

## Day 18: naive RAG, live
- Build the vector store once: `python -m scripts.build_store` (saved on your laptop in the data store folder, not committed).
- Ask one question through every stage: `python -m scripts.ask_day18 "Can a store cancel a promo day?"`
- Score the 50 golden questions: `python -m scripts.baseline` (writes the table to the results folder).
- New client documents arrive in `data/incoming/`. Put one into the store: `python -m scripts.build_store --update data/incoming/<file>`
- No API key is needed: answers come from a stand-in model (`rag/standin.py`). With a key: `--provider gemini` or `--provider anthropic`.

## Day 20: evals, traces and the eval gate
- Eval questions: `eval/golden_set.json` (given), plus your negative questions and edge cases (negative_set.json and edge_cases.json in the eval folder). Check them: `python -m scripts.check_golden`
- Score every answer (faithfulness, answer relevance, context precision): `python -m scripts.eval_run` (writes the report to the results folder and one trace per answer to the traces folder).
- List every made-up claim, with the reason: `python -m scripts.find_hallucinations traces/v1.jsonl`
- Compare two runs (a regression check): `python -m scripts.eval_compare results/eval_v1.json results/eval_tidy.json`
- The eval gate: `python -m scripts.eval_gate` (exit code 1 = must not ship). Your rules go in eval_thresholds.json in the config folder.
- No API key is needed: the noisy stand-in model (`rag/noisy.py`) slips like a real model. Real RAGAS and LangSmith need a key and an account.
