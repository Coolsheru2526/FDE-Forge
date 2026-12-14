"""Day 11 lab result for the Readiness Arena dashboard. No API key needed.

1. This file sits in your day11-starter folder, next to app/ and tests/.
2. Type your name below (as in the participant list). Fill in the 3 lines under "About you".
3. Run:  python lab_day11.py
4. Then from genai/dashboard run:  python devpro.py push 11

It runs the client's Day 11 tests, one group per level (each group can take up to a minute), and saves your result.
It never changes your code or the tests. Run it as often as you like. Your best push counts.
"""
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

# Each level = one group of the client's Day 11 tests (tests/test_day11_checks.py).
LEVELS = [
    ("basic",     "test_a_ or test_b_",    "Challenges A and B: tests catch the hidden bugs, coverage 70%+ with a CI gate, locked tests unchanged"),
    ("stretch",   "test_ch1_ or test_c_",  "Challenge 1 and C: API tests catch the hidden bugs, docs checked against the code"),
    ("challenge", "test_ch2_ or test_pr_", "Challenge 2 and checkpoint: two reviewed skills, PR summary with evidence"),
]

# Count how many times this lab has been run (the "tries" on the dashboard).
tries_file = HERE / ".lab_tries"
tries = int(tries_file.read_text() or 0) + 1 if tries_file.exists() else 1
tries_file.write_text(str(tries))


def run_group(prefix):
    """Run one group of tests. Return (passed, total)."""
    with tempfile.TemporaryDirectory() as tmp:
        report = Path(tmp) / "report.xml"
        subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
             "tests/test_day11_checks.py", "-k", prefix, f"--junitxml={report}"],
            cwd=HERE, capture_output=True, text=True)
        if not report.exists():
            return 0, 0
        suite = ET.parse(report).getroot()
        suite = suite if suite.tag == "testsuite" else suite.find("testsuite")
        total = int(suite.get("tests", 0)) - int(suite.get("skipped", 0))
        failed = int(suite.get("failures", 0)) + int(suite.get("errors", 0))
        return total - failed, total


lab = Lab(name=NAME, day=11, title="Day 11 - Tests, coverage gate, docs and Copilot skills")

for level, prefix, what in LEVELS:
    passed, total = run_group(prefix)
    print(f"{level:9s} {passed}/{total} tests passed  ({what})")
    lab.level(level, done=(total > 0 and passed == total),
              output={"what": what, "passed": passed, "total": total},
              tests=(passed, total), tries=tries)

saved = lab.save(hints_used=HINTS_USED, confidence=CONFIDENCE, learned=LEARNED)

# devpro.py push looks in Downloads, so put a copy there too (next to your quiz result).
downloads = Path.home() / "Downloads"
if downloads.is_dir() and Path(saved).resolve().parent != downloads.resolve():
    shutil.copy(saved, downloads)
    print(f"Copied to {downloads}")
