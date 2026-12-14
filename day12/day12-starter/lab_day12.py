"""Day 12 lab result for the Readiness Arena dashboard. No API key needed.

1. This file sits in your day12 folder, next to app/ and tests/.
2. Type your name below (as in the participant list). Fill in the 3 lines under "About you".
3. Run:  python lab_day12.py
4. Then from genai/dashboard run:  python devpro.py push 12

basic = Challenges A and B, challenge = Challenge 1 (client's Day 12 tests),
stretch = stretch/RESULTS.md from the stretch page exists and is not empty.
It never changes your code or the tests. Run it as often as you like. Your best push counts.
"""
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

# Tests for each level, from the client's Day 12 tests (tests/test_day12_checks.py).
BASIC = ("test_a_ or test_b_", "Challenges A and B: every question through the API, dashboard via the API, smoke test")
CHALLENGE = ("test_done_", "Challenge 1: every item of the done checklist passes")
STRETCH_FILE = HERE / "stretch" / "RESULTS.md"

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
             "tests/test_day12_checks.py", "-k", prefix, f"--junitxml={report}"],
            cwd=HERE, capture_output=True, text=True)
        if not report.exists():
            return 0, 0
        suite = ET.parse(report).getroot()
        suite = suite if suite.tag == "testsuite" else suite.find("testsuite")
        total = int(suite.get("tests", 0)) - int(suite.get("skipped", 0))
        failed = int(suite.get("failures", 0)) + int(suite.get("errors", 0))
        return total - failed, total


lab = Lab(name=NAME, day=12, title="Day 12 - Sprint 1 integration")

# ---------- BASIC: Challenges A and B ----------
passed, total = run_group(BASIC[0])
print(f"basic     {passed}/{total} tests passed  ({BASIC[1]})")
lab.level("basic", done=(total > 0 and passed == total),
          output={"what": BASIC[1], "passed": passed, "total": total},
          tests=(passed, total), tries=tries)

# ---------- STRETCH: stretch page hand-in ----------
has_results = STRETCH_FILE.exists() and STRETCH_FILE.read_text(encoding="utf-8", errors="ignore").strip() != ""
print(f"stretch   {'stretch/RESULTS.md found' if has_results else 'no stretch/RESULTS.md (or it is empty)'}")
lab.level("stretch", done=has_results,
          output={"what": "Stretch page: stretch/RESULTS.md exists and is not empty", "found": has_results},
          tests=(int(has_results), 1), tries=tries)

# ---------- CHALLENGE: Challenge 1 ----------
passed, total = run_group(CHALLENGE[0])
print(f"challenge {passed}/{total} tests passed  ({CHALLENGE[1]})")
lab.level("challenge", done=(total > 0 and passed == total),
          output={"what": CHALLENGE[1], "passed": passed, "total": total},
          tests=(passed, total), tries=tries)

lab.save(hints_used=HINTS_USED, confidence=CONFIDENCE, learned=LEARNED)
