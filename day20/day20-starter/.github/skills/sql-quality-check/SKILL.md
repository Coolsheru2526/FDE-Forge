---
name: sql-quality-check
description: Review one SQL file in sql/ against the team's SQL rules, fix it, and add a test that runs it on known data. Use when asked to check, review or fix a .sql file.
metadata:
  version: "1.0.0"
  owner: "team-3 (Meera, Karthik)"
---

# sql-quality-check

## When to use
- Someone asks to check, review or fix a query in sql/.
- The query runs on the store_days table made by connect_kept() in src/sql_runner.py.

## Constraints

### Locked files
- Never edit tests/ files other than tests/test_sql_queries.py.
- Never edit src/sql_runner.py, data/ or src/report.py.
- After the change, `python -m scripts.check_locked` must print "0 changed".

### Forbidden
- SELECT only. Never write INSERT, UPDATE, DELETE, DROP, ALTER or CREATE.
- Never build SQL by joining text with values. Values come in as named parameters like :store.
- Never change the store_days table or its column names. Never invent a column.
- Never change what the query is for. Keep the file name and the parameters it takes.

### Required tests
- Add one test per query to tests/test_sql_queries.py. It runs the query with run_query() on connect_kept()
  and compares the result with the same number worked out in pandas from load_kept().
- `python -m pytest -q tests/test_sql_queries.py` passes.

## Steps
1. Read the query and its comment: what is it for?
2. Check it against the team's SQL rules:
   - No SELECT *. Name every column.
   - Every column in SELECT is either in GROUP BY or inside SUM, AVG, COUNT, MIN or MAX.
   - Dates are compared as text written YYYY-MM-DD, for example '2015-01-01', never '2015-1-1'.
   - Averages and shares use decimals: AVG(x), or 1.0 * SUM(x) / COUNT(*). Whole-number division cuts off decimals.
   - ORDER BY whenever the order matters.
3. List each problem found, with the line and why it gives a wrong answer.
4. Write the fixed query in the same file.
5. Write the required test and run it.

## Examples

Request: "Check sql/store_month_sales.sql."

Good result:
- Problems: SELECT * with GROUP BY (line 4); integer division (line 4); date '2015-1-1' (line 6)
  drops every month from January to September; no ORDER BY.
- Fixed query returns month and sales_per_day for 2015-01 to 2015-07, oldest first.
- Test: store 1, July 2015 sales_per_day is 4491.33, the same as pandas.

Bad result (reject it):
- The test only checks that some rows came back (len > 0).
- Copilot changes src/sql_runner.py to make the query work.
