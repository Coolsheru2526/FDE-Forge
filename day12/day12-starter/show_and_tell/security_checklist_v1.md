# Security checklist v1 (team: ______)

Tick only what you checked today. Write the evidence: file:line, or the command and its result.

| # | Stage | Check | Done? | Evidence |
|---|---|---|---|---|
| 1 | S2 Load secrets | No key, token or webhook in code or config (`python scripts/scan_secrets.py app config scripts` gives 0 findings) | | |
| 2 | S2 Load secrets | Keys are read from .env by app/settings.py | | |
| 3 | S2 Load secrets | .env is in .gitignore, and `git status` does not show it | | |
| 4 | S2 Load secrets | .env.example has names only | | |
| 5 | S1 Check input | Every question goes through QuestionIn (length, control characters, store id) | | |
| 6 | S1 Check input | Every output file name goes through safe_output_path() | | |
| 7 | S6 Check reply | No eval() or exec() on model output or user input | | |
| 8 | S5 Call model | TLS checks stay on | | |
| 9 | S5 Call model | Debug is off by default, and never prints keys or full prompts | | |
| 10 | S4 Build prompt | Paragraphs are fenced as data (fence_chunks) | | |
| 11 | S4 Build prompt | Paragraphs that look like orders are dropped (drop_flagged) | | |
| 12 | S6 Check reply | Every answer is checked by code after the model (Day 6 scorer) | | |
| 13 | Incident | A leaked key is rotated, not just deleted from the file | | |

## One thing we could not fix today, and our plan
