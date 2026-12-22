"""Day 11. Given: do not edit. The planted bugs that scripts/check_tests.py puts into the code.

Each planted bug is one small, realistic mistake: (id, what goes wrong, file, real text, buggy text).
A good test file fails when a bug is planted. A weak test file still passes.
"""

VALIDATE = {
    "tests": "tests/test_validate_edges.py",
    "bugs": [
        ("V1", "duplicate store-days: the LAST copy stays valid, not the first",
         "src/validate.py", 'keep="first"', 'keep="last"'),
        ("V2", "missing values: rows with an empty field are let through",
         "src/validate.py", 'flag(df[NEEDED].isna().any(axis=1), "missing value")', "pass"),
        ("V3", "invalid dates: 31/07/2015 is read as a real date",
         "src/validate.py", 'format="%Y-%m-%d", errors="coerce"', 'format="mixed", dayfirst=True, errors="coerce"'),
        ("V4", "closed-store rows: a closed day with 0 sales is rejected",
         "src/validate.py", '(df["Open"] == 0) & (df["Sales"] > 0)', '(df["Open"] == 0) & (df["Sales"] >= 0)'),
        ("V5", "promo flags: Promo = 2 is accepted",
         "src/validate.py", "isin([0, 1])", "isin([0, 1, 2])"),
        ("V6", "lost rows: a rejected row with an empty field disappears",
         "src/validate.py", 'rejects["reason"] = reasons[bad]\n',
         'rejects["reason"] = reasons[bad]\n    rejects = rejects.dropna(subset=NEEDED)\n'),
    ],
}

DAYS = {
    "tests": "tests/test_store_days.py",
    "bugs": [
        ("D1", "no key needed: anyone can call /store/{id}/days",
         "app/api.py", 'summary="Day-by-day sales for one store", dependencies=PROTECTED)',
         'summary="Day-by-day sales for one store")'),
        ("D2", "promo flag ignored: promo=1 returns every day",
         "app/api_logic.py", 'rows = rows[rows["Promo"] == promo]', "rows = rows"),
        ("D3", "dates in the wrong order are accepted",
         "app/api.py",
         '    if end < start:\n        raise HTTPException(status_code=422, detail="end must be on or after start")\n'
         '    if start < FIRST_DAY or end > LAST_DAY:\n'
         '        raise HTTPException(status_code=422, detail="dates must be between 2013-01-01 and 2015-07-31")\n'
         '    if end - start',
         '    if start < FIRST_DAY or end > LAST_DAY:\n'
         '        raise HTTPException(status_code=422, detail="dates must be between 2013-01-01 and 2015-07-31")\n'
         '    if end - start'),
        ("D4", "the 31-day limit lets 32 days through",
         "app/api.py", "if end - start >= timedelta(days=MAX_DAYS)", "if end - start > timedelta(days=MAX_DAYS)"),
        ("D5", "a store not in the data replies 200 with an empty list, not 404",
         "app/api_logic.py",
         '    if store_id not in set(df["Store"]):\n        return None\n    rows = df[',
         '    rows = df['),
        ("D6", "the last day asked for is left out",
         "app/api_logic.py", '(df["Date"] <= pd.Timestamp(end))]', '(df["Date"] < pd.Timestamp(end))]'),
    ],
}

# The client's own Day 6 tests for validate_sales, checked against the same planted bugs.
CLIENT = {"tests": "tests/test_validate.py", "bugs": VALIDATE["bugs"]}

TARGETS = {"validate": VALIDATE, "days": DAYS, "client": CLIENT}
