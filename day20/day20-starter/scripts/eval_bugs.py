"""Day 20. Given: do not edit. Small, realistic bugs that scripts/check_harness.py plants in rag/evals.py.

Each bug: (id, what goes wrong, real text, buggy text). A good test file fails when a bug is planted.
"""

FILE = "rag/evals.py"
BUGS = [
    ("H1", "the scorer is too easy: 30% of words is enough",
     "SUPPORT = 0.6", "SUPPORT = 0.3"),
    ("H2", "numbers are not checked, so a changed number counts as supported",
     "    if not numbers(claim) <= numbers(text):\n        return False\n", ""),
    ("H3", "[citation labels] are left inside the claims",
     "    text = LABEL.sub(\" \", answer_text)\n    parts", "    text = answer_text\n    parts"),
    ("H4", "faithfulness counts the made-up claims instead of the supported ones",
     "round((len(found) - len(bad)) / len(found), 2)", "round(len(bad) / len(found), 2)"),
    ("H5", "context precision ignores rank: a right chunk at the bottom scores like one at the top",
     "total += hits / seen", "total += 1"),
    ("H6", "a question that must be refused passes even when the assistant answers",
     'out["refusal_ok"] = refused\n', 'out["refusal_ok"] = True\n'),
]
