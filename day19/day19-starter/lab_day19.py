"""Day 19 lab result for the Readiness Arena dashboard. No API key needed.

1. This file sits in your day19 folder, next to rag/ and tests/.
2. Type your name below (as in the participant list). Fill in the 3 lines under "About you".
3. Run:  python lab_day19.py
4. Then from genai/dashboard run:  python devpro.py push 19

basic     = Challenges A and B (rewrite, MultiQuery, hybrid, re-rank tests)
challenge = Challenges 1 and 2 tests + results/before_after.md (target met) + the follow-up check (9 turns)
            + results/day19_review.md (your write-up)
stretch   = the 3 stretch assignments, handed in as stretch/RESULTS.md (one section each: S1, S2, S3)
It never changes your code, your files or the tests. Run it as often as you like. Your best push counts.
"""
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.append(str(Path.home() / "genai" / "dashboard"))   # where devpro setup put forge_save.py
sys.path.append(str(HERE))                                   # or a copy next to this file
from forge_save import Lab

NAME = "Your Name"   # <-- type your full name here

# ---------- About you (edit before you run) ----------
HINTS_USED = 0    # how many hints you got today
CONFIDENCE = 3    # 1 (lost) to 5 (could teach it)
LEARNED = "Type one thing you learned today"
# -----------------------------------------------------

TESTS = ["tests/test_day19_advanced.py"]
BEFORE_AFTER = HERE / "results" / "before_after.md"
REVIEW = HERE / "results" / "day19_review.md"
RESULTS = HERE / "stretch" / "RESULTS.md"

# Count how many times this lab has been run (the "tries" on the dashboard).
tries_file = HERE / ".lab_tries"
tries = int(tries_file.read_text() or 0) + 1 if tries_file.exists() else 1
tries_file.write_text(str(tries))


def run_tests(files, select):
    """Run the tests whose names match select (pytest -k). Return (passed, total)."""
    with tempfile.TemporaryDirectory() as tmp:
        report = Path(tmp) / "report.xml"
        subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *files, "-k", select,
             f"--junitxml={report}"],
            cwd=HERE, capture_output=True, text=True, check=False)
        if not report.exists():
            return 0, 0
        suite = ET.parse(report).getroot()
        suite = suite if suite.tag == "testsuite" else suite.find("testsuite")
        total = int(suite.get("tests", 0)) - int(suite.get("skipped", 0))
        failed = int(suite.get("failures", 0)) + int(suite.get("errors", 0))
        return total - failed, total


def read(path):
    return path.read_text(encoding="utf-8", errors="ignore") if path.exists() else ""


def sections(text):
    """Split markdown into {heading: body} at lines starting with "## "."""
    out, name = {}, None
    for line in text.splitlines():
        if line.startswith("## "):
            name = line[3:].strip()
            out[name] = []
        elif line.startswith("# "):
            name = None
        elif name is not None:
            out[name].append(line)
    return {k: "\n".join(v) for k, v in out.items()}


def find(d, word):
    for k, v in d.items():
        if word.lower() in k.lower():
            return v
    return ""


def scores(text):
    """Every score written like 0.89 in the text."""
    return {float(s) for s in re.findall(r"\b[01]\.\d{2}\b", text)}


def followups():
    """Run scripts/followups.py. Return how many of the 9 turns Day 19 passed."""
    r = subprocess.run([sys.executable, "-m", "scripts.followups"],
                       cwd=HERE, capture_output=True, text=True, check=False)
    m = re.search(r"Day 19 (\d+) of 9", r.stdout)
    return int(m.group(1)) if m else 0


def review_checks():
    ba, text = read(BEFORE_AFTER), read(REVIEW)
    rows = [ln for ln in text.splitlines() if ln.startswith("|") and len(scores(ln)) >= 1]
    return [
        ("results/before_after.md says TARGET MET", "TARGET MET" in ba),
        ("day19_review.md: a table of 3 or more set-ups, each with a score like 0.89", len(rows) >= 3),
        ("day19_review.md names a golden question that got WORSE, by its G id", re.search(r"\bG\d\d\b", text) is not None
         and re.search(r"worse|broke|regress|now fails", text, re.IGNORECASE) is not None),
        ("day19_review.md: the cost of your set-up per question (calls or tokens), 150+ words",
         re.search(r"call|token|cost", text, re.IGNORECASE) is not None and len(text.split()) >= 150),
    ]


def stretch_checks():
    parts = sections(read(RESULTS))
    s1, s2, s3 = (find(parts, k) for k in ("S1", "S2", "S3"))
    rows = lambda s: [ln for ln in s.splitlines() if ln.startswith("|") and re.search(r"\d", ln)]  # noqa: E731
    return [
        ("S1 answers it should refuse: an S1 section with G ids and two end-to-end scores",
         len(s1.split()) >= 30 and re.search(r"\bG\d\d\b", s1) is not None and len(scores(s1)) >= 2),
        ("S2 the cheapest set-up: an S2 section with a table of 3+ set-ups, their calls per question and scores",
         len(s2.split()) >= 30 and len(rows(s2)) >= 3 and re.search(r"call", s2, re.IGNORECASE) is not None),
        ("S3 follow-up traps: an S3 section with 3+ chat turns that break, and what each became",
         len(s3.split()) >= 30 and len([ln for ln in s3.splitlines() if ln.strip().startswith(("|", "-", "*"))]) >= 3),
    ]


lab = Lab(name=NAME, day=19, title="Day 19 - Advanced RAG: MultiQuery, re-rank, parents, follow-ups")

# ---------- BASIC: Challenges A and B ----------
what = "Challenges A and B: rewrite, MultiQuery, rank fusion, hybrid, re-rank"
passed, total = run_tests(TESTS, "a1 or a2 or a3 or b1 or b2 or b3")
print(f"basic     {passed}/{total} tests passed  ({what})")
lab.level("basic", done=(total > 0 and passed == total),
          output={"what": what, "passed": passed, "total": total},
          tests=(passed, total), tries=tries)

# ---------- STRETCH ----------
what = "Stretch S1, S2, S3: stretch/RESULTS.md with one section each"
checks = stretch_checks()
ok = sum(1 for _, good in checks if good)
print(f"stretch   {ok}/{len(checks)} checks passed  ({what})")
for name, good in checks:
    print(f"          {'OK     ' if good else 'NOT YET'} {name}")
lab.level("stretch", done=(ok == len(checks)),
          output={"what": what, "passed": ok, "total": len(checks),
                  "checks": {name: good for name, good in checks}},
          tests=(ok, len(checks)), tries=tries)

# ---------- CHALLENGE: Challenges 1 and 2 ----------
what = "Challenge 1 (+15% search, parents) + Challenge 2 (3-turn follow-ups) + write-up"
t_passed, t_total = run_tests(TESTS, "c1 or c2 or d1")
checks = review_checks()
r_ok = sum(1 for _, good in checks if good)
f_ok = followups()
passed, total = t_passed + r_ok + f_ok, t_total + len(checks) + 9
print(f"challenge {passed}/{total} passed  ({what})")
print(f"          tests {t_passed}/{t_total}")
for name, good in checks:
    print(f"          {'OK     ' if good else 'NOT YET'} {name}")
print(f"          follow-ups {f_ok}/9 turns passed")
lab.level("challenge", done=(t_total > 0 and passed == total),
          output={"what": what, "passed": passed, "total": total, "tests": [t_passed, t_total],
                  "write_up": {name: good for name, good in checks}, "followups": [f_ok, 9]},
          tests=(passed, total), tries=tries)

saved = lab.save(hints_used=HINTS_USED, confidence=CONFIDENCE, learned=LEARNED)

# devpro.py push looks in Downloads, so put a copy there too (next to your quiz result).
downloads = Path.home() / "Downloads"
if saved and downloads.is_dir() and Path(saved).resolve().parent != downloads.resolve():
    shutil.copy(saved, downloads)
    print(f"Copied to {downloads}")
