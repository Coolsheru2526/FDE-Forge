---
name: data-validation
description: Add or change a rule in validate_sales() for Rossmann store-day rows, with the tests that prove it. Use when asked to reject, flag or allow rows in src/validate.py.
metadata:
  version: "1.0.0"
  owner: "team-3 (Asha, Ravi)"
---

# data-validation

## When to use
- The request is about which store-day rows are valid or rejected: a new rule, a changed rule, a new reason text.
- Not for cleaning or fixing values. We never change a value; we only reject rows with a reason.

## Constraints

### Locked files
- Never edit tests/test_validate.py, tests/conftest.py or any other client test in tests/.
- Never edit src/report.py (promo_uplift() is UAT-locked).
- After the change, `python -m scripts.check_locked` must print "0 changed".

### Forbidden
- Never drop, rename, reorder or change the type of a column. valid_df keeps the original columns only.
- Never lose a row: len(valid) + len(rejects) == len(df). Never delete rows; reject them with a reason.
- Never change the input df. Never invent a column (real columns are listed in .github/copilot-instructions.md).
- Never change the text of an existing reason. New reasons are lower case, a few words.
- Never add a library.

### Required tests
- Add tests to tests/test_validate_edges.py only: one row that breaks the new rule (exact reason),
  one row that just passes it (stays valid), and one row that breaks two rules (both reasons, joined with "; ").
- `python -m pytest -q` passes, and `python -m scripts.check_tests validate` still prints "6 of 6".

## Steps
1. Restate the rule in one line, with the exact reason text. Ask if the rule is unclear.
2. Add one flag(...) line in validate_sales(), and one line to its docstring list.
3. Add the three required tests.
4. Run the commands under Required tests and paste their last lines.
5. List every file you changed. It must be src/validate.py and tests/test_validate_edges.py only.

## Examples

Request: "Reject rows where the store is closed but has customers."

Good result:
- src/validate.py, one new line after "closed but has sales":
  `flag((df["Open"] == 0) & (df["Customers"] > 0), "closed but has customers")`
- Docstring line: "closed but has customers"  Open is 0 and Customers is above 0
- Tests: Open 0 with 3 customers is rejected with "closed but has customers"; Open 0 with 0 customers
  stays valid; Open 0 with 120 sales and 3 customers gives "closed but has sales; closed but has customers".

Bad result (reject it):
- Copilot changes tests/test_validate.py so a failing client test passes.
- Copilot sets Customers to 0 on closed days instead of rejecting the row: that changes a value.
