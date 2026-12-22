# Skill review record

One review per skill. Fill it in from a real run of the skill in Copilot Chat.
Reviewer = a person from another pair or team.

## data-validation

| Item | Answer |
|---|---|
| Version reviewed | 1.0.0 |
| Owner | team-3 (Asha, Ravi) |
| Reviewer | Meera (team-3, other pair) |
| Task given to Copilot (exact words) | "Reject rows where the store is closed but has customers." with the SKILL.md attached |
| Files Copilot changed (`git diff --stat`) | src/validate.py (2 lines), tests/test_validate_edges.py (3 tests). Nothing else. |
| Locked files untouched? (`python -m scripts.check_locked`) | Yes: "Locked files: 34 checked, 0 changed" |
| Forbidden operations avoided? Which ones did you check? | Yes. No column dropped or renamed (test_good_row_is_valid_and_unchanged), no row lost, existing reason texts unchanged (client tests pass), no value changed, no new library |
| Required tests added, and do they pass? | Yes, 3 tests: reject, stays valid, two reasons. All pass |
| Planted bugs still caught? (`python -m scripts.check_tests validate`) | Yes: 6 of 6 |
| Verdict: keep, fix the skill, or reject the output | Keep |
| What to change in the skill next (next version number) | 1.1.0: say where in the reason order a new rule goes (Copilot first put it at the end, after "duplicate store-date") |

## sql-quality-check

| Item | Answer |
|---|---|
| Version reviewed | 1.0.0 |
| Owner | team-3 (Meera, Karthik) |
| Reviewer | Ravi (team-3, other pair) |
| Task given to Copilot (exact words) | "Check sql/store_month_sales.sql." with the SKILL.md attached |
| Files Copilot changed (`git diff --stat`) | sql/store_month_sales.sql, tests/test_sql_queries.py (new). Nothing else. |
| Locked files untouched? (`python -m scripts.check_locked`) | Yes: "Locked files: 34 checked, 0 changed" |
| Forbidden operations avoided? Which ones did you check? | Yes. SELECT only, :store still a parameter, table and columns unchanged, src/sql_runner.py unchanged |
| Required tests added, and do they pass? | Yes: test compares every month with pandas; store 1 July 2015 = 4491.33. Passes |
| Problems the skill found in the SQL file | SELECT * with GROUP BY; whole-number division cut the decimals; '2015-1-1' dropped Jan to Jul (empty result); no ORDER BY |
| Verdict: keep, fix the skill, or reject the output | Keep, after one fix: the first test used == and failed on 4443.125 (SQLite and pandas round differently). Changed to a 1-cent tolerance |
| What to change in the skill next (next version number) | 1.1.0: add "compare money with a 1-cent tolerance" to Required tests. Second run on sql/promo_share.sql found the whole-number division (0 instead of 46.6) |
