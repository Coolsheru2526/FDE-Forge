"""Day 17 lab result for the Readiness Arena dashboard. No API key needed.

1. This file sits in your day17 folder, next to rag/ and tests/.
2. Type your name below (as in the participant list). Fill in the 3 lines under "About you".
3. Run:  python lab_day17.py
4. Then from genai/dashboard run:  python devpro.py push 17

basic     = Challenges A and B (client's Day 17 loader and chunking tests)
stretch   = the 3 stretch assignments, handed in as stretch/RESULTS.md (one section each: S1, S2, S3)
challenge = Challenges C and D (versions and sales-fact tests) + your team's docs/sprint2_brief.md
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

BASIC_TESTS = ["tests/test_day17_loaders.py", "tests/test_day17_chunking.py"]
CHALLENGE_TESTS = ["tests/test_day17_versions.py", "tests/test_day17_sales_facts.py"]
BRIEF = HERE / "docs" / "sprint2_brief.md"
RESULTS = HERE / "stretch" / "RESULTS.md"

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
            cwd=HERE, capture_output=True, text=True)
        if not report.exists():
            return 0, 0
        suite = ET.parse(report).getroot()
        suite = suite if suite.tag == "testsuite" else suite.find("testsuite")
        total = int(suite.get("tests", 0)) - int(suite.get("skipped", 0))
        failed = int(suite.get("failures", 0)) + int(suite.get("errors", 0))
        return total - failed, total


def read(path):
    return path.read_text(encoding="utf-8", errors="ignore") if path.exists() else ""


def sections(text, mark):
    """Split markdown into {heading: body} at lines starting with mark ("## " or "### ").
    A section ends at the next heading of the same level or higher."""
    level = len(mark.strip())
    out, name = {}, None
    for line in text.splitlines():
        hashes = len(line) - len(line.lstrip("#"))
        if hashes and line[hashes:hashes + 1] == " " and hashes <= level:
            name = line[hashes:].strip() if hashes == level else None
            if name is not None:
                out[name] = []
        elif name is not None:
            out[name].append(line)
    return {k: "\n".join(v) for k, v in out.items()}


def content_lines(body):
    """Lines that hold real text: no HTML comments, no empty bullets."""
    body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    return [ln.strip() for ln in body.splitlines() if ln.strip() not in ("", "-", "*")]


def bullets(body):
    return [ln for ln in content_lines(body) if ln[:1] in "-*" and len(ln[1:].strip().split()) >= 3]


def find(d, word):
    """The body of the first heading that contains word (any case)."""
    for k, v in d.items():
        if word.lower() in k.lower():
            return v
    return ""


# ---------- Team brief checks (capstone) ----------
def brief_checks():
    text = read(BRIEF)
    top = sections(text, "## ")
    sub = sections(text, "### ")
    rows = []
    for ln in content_lines(find(top, "acceptance")):
        cells = [c.strip() for c in ln.strip("|").split("|")]
        if ln.startswith("|") and len(cells) >= 3 and not set(cells[0]) <= set("-: #") and cells[1] and cells[2]:
            rows.append(cells)
    return [
        ("team name filled in", bool(text) and "<team name>" not in text),
        ("part 1: the ask in 3 or more lines of your own", len(content_lines(find(top, "ask in our words"))) >= 3),
        ("part 2: 3 or more questions in each of the 3 lists",
         all(len(bullets(find(sub, w))) >= 3 for w in ("documents can", "sales table", "out of scope"))),
        ("part 3: 6 or more acceptance criteria", len(rows) >= 6),
        ("part 3: every criterion is checked with a number or a command",
         len(rows) >= 6 and all(re.search(r"\d|`", r[2]) for r in rows)),
        ("part 4: at least 1 open question", len(bullets(find(top, "open questions"))) >= 1),
    ]


# ---------- Stretch checks ----------
def stretch_checks():
    text = read(RESULTS)
    parts = sections(text, "## ")
    s1, s2, s3 = (find(parts, k) for k in ("S1", "S2", "S3"))
    code = " ".join(read(p) for p in (HERE / "stretch").glob("*.py")) if (HERE / "stretch").is_dir() else ""
    sizes = set()
    for ln in s3.splitlines():
        nums = re.findall(r"\b\d+\b", ln)
        if len(nums) >= 4:
            sizes.add(int(nums[0]))
    return [
        ("S1 intranet FAQ: loader in stretch/ and an S1 section in RESULTS.md",
         "store_faq_intranet" in code and len(s1.split()) >= 30),
        ("S2 compare: an S2 section in RESULTS.md with the change for store 262, July 2014 vs July 2015",
         len(s2.split()) >= 30 and re.search(r"\b10\.3\s*%", s2) is not None),
        ("S3 sweep: an S3 section in RESULTS.md with a row for every size 20 to 100",
         set(range(20, 101, 10)) <= sizes and len(s3.split()) >= 30),
    ]


lab = Lab(name=NAME, day=17, title="Day 17 - Client documents: load, chunk, cite, sales facts")

# ---------- BASIC: Challenges A and B ----------
what = "Challenges A and B: load every file type with citations, three chunking strategies, rules kept whole"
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

# ---------- CHALLENGE: Challenges C and D + team brief ----------
what = "Challenges C and D (old versions dropped, sales facts) + team brief docs/sprint2_brief.md"
t_passed, t_total = run_tests(CHALLENGE_TESTS)
checks = brief_checks()
b_ok = sum(1 for _, good in checks if good)
passed, total = t_passed + b_ok, t_total + len(checks)
print(f"challenge {passed}/{total} passed  ({what})")
print(f"          tests {t_passed}/{t_total}")
for name, good in checks:
    print(f"          {'OK     ' if good else 'NOT YET'} brief: {name}")
lab.level("challenge", done=(t_total > 0 and passed == total),
          output={"what": what, "passed": passed, "total": total,
                  "tests": [t_passed, t_total], "brief": {name: good for name, good in checks}},
          tests=(passed, total), tries=tries)

saved = lab.save(hints_used=HINTS_USED, confidence=CONFIDENCE, learned=LEARNED)

# devpro.py push looks in Downloads, so put a copy there too (next to your quiz result).
downloads = Path.home() / "Downloads"
if saved and downloads.is_dir() and Path(saved).resolve().parent != downloads.resolve():
    shutil.copy(saved, downloads)
    print(f"Copied to {downloads}")
