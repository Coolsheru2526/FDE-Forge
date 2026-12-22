"""Day 18 lab result for the Readiness Arena dashboard. No API key needed.

1. This file sits in your day18 folder, next to rag/ and tests/.
2. Type your name below (as in the participant list). Fill in the 3 lines under "About you".
3. Run:  python lab_day18.py
4. Then from genai/dashboard run:  python devpro.py push 18

basic     = Challenges A and B (the client's store and pipeline tests)
challenge = Challenge C tests + results/baseline.md + results/baseline_review.md + the capstone check (6 questions)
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

BASIC_TESTS = ["tests/test_day18_store.py", "tests/test_day18_pipeline.py"]
CHALLENGE_TESTS = ["tests/test_day18_baseline.py"]
BASELINE = HERE / "results" / "baseline.md"
REVIEW = HERE / "results" / "baseline_review.md"
RESULTS = HERE / "stretch" / "RESULTS.md"
STAGES = ("route", "search", "answer", "citation")

# Count how many times this lab has been run (the "tries" on the dashboard).
tries_file = HERE / ".lab_tries"
tries = int(tries_file.read_text() or 0) + 1 if tries_file.exists() else 1
tries_file.write_text(str(tries))


def run_tests(files):
    """Run some test files. Return (passed, total)."""
    with tempfile.TemporaryDirectory() as tmp:
        report = Path(tmp) / "report.xml"
        subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
             *files, f"--junitxml={report}"],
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
    """The body of the first heading that contains word (any case)."""
    for k, v in d.items():
        if word.lower() in k.lower():
            return v
    return ""


def scores(text):
    """Every score written like 0.78 in the text."""
    return {float(s) for s in re.findall(r"\b[01]\.\d{2}\b", text)}


def capstone():
    """Run scripts/capstone_check.py. Return how many of the 6 questions passed."""
    r = subprocess.run([sys.executable, "-m", "scripts.capstone_check"],
                       cwd=HERE, capture_output=True, text=True, check=False)
    m = re.search(r"Capstone check: (\d+) of 6 passed", r.stdout)
    return int(m.group(1)) if m else 0


# ---------- Challenge C write-up checks ----------
def review_checks():
    base, text = read(BASELINE), read(REVIEW)
    top = "\n".join([ln for ln in text.splitlines() if ln.strip()][:5])
    graded = [ln for ln in base.splitlines() if re.match(r"\|\s*G\d\d\s*\|", ln)]
    rows = [ln for ln in text.splitlines()
            if ln.startswith("|") and re.search(r"\bG\d\d\b", ln) and any(s in ln.lower() for s in STAGES)]
    stages = {s for ln in rows for s in STAGES if s in ln.lower()}
    return [
        ("results/baseline.md grades all 50 golden questions", len(graded) == 50),
        ("baseline_review.md starts with your Baseline line", re.search(r"Baseline: \d+ of 50", top) is not None),
        ("Level 1-2: a table of 5 or more failures (G ids), with their stage", len(rows) >= 5),
        ("the failures come from 3 or more stages", len(stages) >= 3),
        ("Level 3: one fix with a before and an after score (two scores like 0.78)", len(scores(text)) >= 2),
        ("Level 4: what the fix costs, with a number", re.search(r"cost|token|worse|broke", text, re.IGNORECASE) is not None
         and len(text.split()) >= 150),
    ]


# ---------- Stretch checks ----------
def stretch_checks():
    text = read(RESULTS)
    parts = sections(text)
    s1, s2, s3 = (find(parts, k) for k in ("S1", "S2", "S3"))
    code = " ".join(read(p) for p in (HERE / "stretch").glob("*.py")) if (HERE / "stretch").is_dir() else ""
    s2_rows = [ln for ln in s2.splitlines() if ln.startswith("|") and len(re.findall(r"\b\d+\b", ln)) >= 2]
    return [
        ("S1 stale golden set: a guard in stretch/ and an S1 section with the stale questions and both scores",
         "golden" in code and len(s1.split()) >= 30 and len(set(re.findall(r"\bG\d\d\b", s1))) >= 5
         and len(scores(s1)) >= 2),
        ("S2 prove the checker: an S2 section with a table of 4 or more ways of breaking, and the count of good answers wrongly blocked",
         len(s2.split()) >= 30 and len(s2_rows) >= 4 and re.search(r"good answers?", s2, re.IGNORECASE) is not None),
        ("S3 fix what first: an S3 section with a score for each of the 4 stages and your advice",
         len(s3.split()) >= 30 and all(s in s3.lower() for s in STAGES) and len(scores(s3)) >= 3),
    ]


lab = Lab(name=NAME, day=18, title="Day 18 - Naive RAG: store, checked cited answers, baseline")

# ---------- BASIC: Challenges A and B ----------
what = "Challenges A and B: a vector store that follows the client's rules, one live checked answer"
passed, total = run_tests(BASIC_TESTS)
print(f"basic     {passed}/{total} tests passed  ({what})")
lab.level("basic", done=(total > 0 and passed == total),
          output={"what": what, "passed": passed, "total": total},
          tests=(passed, total), tries=tries)

# ---------- STRETCH: the 3 stretch assignments ----------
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

# ---------- CHALLENGE: Challenge C + write-up + capstone ----------
what = "Challenge C (baseline tests + write-up) + capstone /v2/ask (6 client questions)"
t_passed, t_total = run_tests(CHALLENGE_TESTS)
checks = review_checks()
r_ok = sum(1 for _, good in checks if good)
k_ok = capstone()
passed, total = t_passed + r_ok + k_ok, t_total + len(checks) + 6
print(f"challenge {passed}/{total} passed  ({what})")
print(f"          tests {t_passed}/{t_total}")
for name, good in checks:
    print(f"          {'OK     ' if good else 'NOT YET'} write-up: {name}")
print(f"          capstone {k_ok}/6 questions passed")
lab.level("challenge", done=(t_total > 0 and passed == total),
          output={"what": what, "passed": passed, "total": total, "tests": [t_passed, t_total],
                  "write_up": {name: good for name, good in checks}, "capstone": [k_ok, 6]},
          tests=(passed, total), tries=tries)

saved = lab.save(hints_used=HINTS_USED, confidence=CONFIDENCE, learned=LEARNED)

# devpro.py push looks in Downloads, so put a copy there too (next to your quiz result).
downloads = Path.home() / "Downloads"
if saved and downloads.is_dir() and Path(saved).resolve().parent != downloads.resolve():
    shutil.copy(saved, downloads)
    print(f"Copied to {downloads}")
