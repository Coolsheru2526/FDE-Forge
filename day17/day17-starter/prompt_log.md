# prompt_log.md

One entry per prompt you keep. Anyone should be able to repeat your result from this file.

| # | Date / time | Tool + model | Task | Original prompt (file or text) | Improved prompt (file) | Key differences | Result (tests / A-B numbers) | Accepted? |
|---|---|---|---|---|---|---|---|---|
| 1 | 3 Dec 10:30 | Copilot Chat, GPT-4.1 | validate_sales() | prompts/weak_clean.md | prompts/validate_sales_prompt.md | Real column names; YYYY-MM-DD only; closed day valid; 6 rules with exact reason text; rejects table; edit only src/validate.py | 9/9 tests pass on the 2nd try (1st try converted Date in place) | Yes: tests pass and diff is 1 file |
| 2 | 3 Dec 11:50 | Copilot Chat, GPT-4.1 | refactor weekly_sales_by_store | "refactor this file" | prompts/library/refactor_one_function.md | Names one function and lines 5-28; keeps column names and order; promo_uplift locked | 5/5 tests; diff only lines 5-28 | Yes, after rejecting a rename of AvgCustomers |
| 3 | 3 Dec 12:20 | Copilot Chat, GPT-4.1 | diagnose planted bug | "fix the failing test" | prompts/library/debug_failing_test.md | Asks why first; names the test and file; bans test edits | Chat pointed to line 22; first fix also edited the test | Kept line 22 only; rejected test change |
| 4 | 3 Dec 3:40 | Claude Haiku 5.5 via app | grounded answers | prompts/answer_v1.md | prompts/answer_v2.md | Only the 3 paragraphs; label after every fact; copy numbers exactly; fixed refusal; association not cause; JSON only; 2 examples | A 15 -> B 1 hallucinated of 33; 1 over-refusal; PASS | Yes |
