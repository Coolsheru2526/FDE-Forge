# Pull request: Day 11 tests, docs and skills

Team: team-3 (answer key)

## What changed
- New tests: tests/test_validate_edges.py (13 tests, rewritten from Copilot's 8 weak ones), tests/test_store_days.py (10),
  tests/test_claims_more.py (8), tests/test_retrieve.py (6), tests/test_sql_queries.py (2).
- CI: .github/workflows/tests.yml runs the locked-file check and the tests with a 70% coverage gate on every push and pull request.
- Docs: docstrings for 7 functions, docs/data_dictionary.md (18 columns), README.md checked line by line (docs/claim_check.md).
- Skills: .github/skills/data-validation and .github/skills/sql-quality-check (v1.0.0), reviewed in docs/skill_review.md.
- Code changed by a skill: one rule in src/validate.py ("closed but has customers"); sql/store_month_sales.sql and sql/promo_share.sql fixed.

## Why
- The client's QA lead: "No tests, no release." Coverage was 65.02% and Copilot's tests caught 1 of 6 planted bugs.
- The README draft had 8 false statements, 5 of them about the API the mobile team builds on.

## Quality evidence
| Check | Before today | After | Command |
|---|---|---|---|
| Tests | 14 failed, 210 passed | 255 passed | `python -m pytest -q` |
| Coverage (total) | 65.02% | 73.93% | `python -m pytest -q --cov --cov-report=term-missing` |
| Planted bugs caught, validation tests | 1 of 6 | 6 of 6 | `python -m scripts.check_tests validate` |
| Planted bugs caught, API tests | no tests | 6 of 6 | `python -m scripts.check_tests days` |
| Locked files changed | 0 | 0 | `python -m scripts.check_locked` |
| Doc problems | 11 | 0 | `python -m scripts.check_docs` |

## Risks
- Coverage counts lines that ran, not lines that were checked: app/api_logic.py lines 80 and 83 (live model paths) are still untested.
- app/chat.py is left out of coverage on purpose (screen code, checked by hand). The reason is written in .coveragerc.
- The new validate rule rejects closed days with customers. If old files have such rows, they now show up in rejects.

## How to review
- Run the commands in the table and compare the last lines.
- Read the git diff of src/validate.py and sql/: the only behaviour changes.
- Open docs/skill_review.md: both skills were run and reviewed by someone who did not write them.
