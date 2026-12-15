# Code freeze checklist (Capstone Day 2, 5:00 PM)

Run these 4 checks on the team laptop, in the team folder:

| Check | Command | Must show |
|---|---|---|
| All tests pass | python -m pytest -q | 0 failed |
| Definition of done | python -m scripts.check_done | Done: 8 of 8 |
| Locked files untouched | python -m scripts.check_locked | 0 changed |
| No secrets in code | python -m scripts.scan_secrets | No secrets found. |

Then save the frozen version:

    git add -A
    git commit -m "Sprint 1 freeze"
    git tag sprint1-freeze

Upload by 5:00 PM:
- your slides, saved as PDF
- docs/scope.md
- docs/demo_script.md (your defense script)
- a zip of the team folder

No code changes after 5:00 PM. On defense day you demo the tagged version.
