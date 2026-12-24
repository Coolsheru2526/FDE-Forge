"""Day 20 lab result for the Readiness Arena dashboard. No API key needed.

1. This file sits in your day20 folder, next to rag/ and tests/.
2. Type your name below (as in the participant list). Fill in the 3 lines under "About you".
3. Build the store once if you have not:  python -m scripts.build_store
4. Run:  python lab_day20.py
5. Then from genai/dashboard run:  python devpro.py push 20

basic     = Challenges A, B and C (the client's tests) + your 5 negative questions + all 41 claims labelled
stretch   = the 3 stretch assignments, handed in as stretch/RESULTS.md (one section each: S1, S2, S3)
challenge = Challenge D (your harness catches every planted bug) + Challenge G (the eval gate) + the capstone
It never changes your code, your files or the tests. Run it as often as you like. Your best push counts.
"""
import json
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

BASIC_TESTS = ["tests/test_day20_golden.py", "tests/test_day20_evals.py", "tests/test_day20_trace.py"]
CHALLENGE_TESTS = ["tests/test_day20_gate.py", "tests/test_day20_capstone.py"]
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


def run_py(code, timeout=600):
    """Run a few lines of Python in this folder. Return its printed output ("" if it failed)."""
    r = subprocess.run([sys.executable, "-c", code], cwd=HERE, capture_output=True, text=True, timeout=timeout)
    lines = r.stdout.strip().splitlines()
    return lines[-1] if r.returncode == 0 and lines else ""


def read(path):
    return path.read_text(encoding="utf-8", errors="ignore") if path.exists() else ""


def read_json(path):
    try:
        return json.loads(read(path))
    except ValueError:
        return {}


def sections(text):
    """Split markdown into {heading: body} at lines starting with '## '."""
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


# ---------- Basic: your own eval sets ----------
def basic_checks():
    usable = run_py(
        "from rag.golden import read_set, problems\n"
        "seen=set(); qs=read_set('negative_set')\n"
        "ok=[q for q in qs if not problems(q, seen) and q.get('kind')=='refuse']\n"
        "print(len(ok))")
    review = read_json(HERE / "eval" / "human_review.json").get("answers", [])
    labels = [c.get("label") for a in review for c in a.get("claims", [])]
    done = sum(1 for x in labels if x in ("supported", "made up"))
    return [
        ("Challenge A: 5 or more usable questions in eval/negative_set.json", usable.isdigit() and int(usable) >= 5),
        ("Challenge A: every claim in eval/human_review.json labelled", len(labels) > 0 and done == len(labels)),
    ]


# ---------- Challenge: harness, gate, policy, workflow ----------
GATE_CODE = """
import json
from pathlib import Path
from rag.gate import check_gate
from rag.pipeline import TEMPLATE
from scripts.eval_run import run_suite
t = json.loads(Path('config/eval_thresholds.json').read_text(encoding='utf-8'))
b = Path('config/eval_baseline.json')
b = json.loads(b.read_text(encoding='utf-8')) if b.exists() else None
own = check_gate(run_suite(TEMPLATE, 'noisy', 3, 'lab')['summary'], t, b)
tidy = check_gate(run_suite(Path('prompts/rag_answer_tidy.md'), 'noisy', 3, 'lab')['summary'], t, b)
print(json.dumps({'own': len(own), 'tidy': len(tidy), 'floor': t.get('faithfulness_min')}))
"""


def challenge_checks():
    harness = HERE / "tests" / "test_eval_harness.py"
    caught = ""
    if harness.exists():
        r = subprocess.run([sys.executable, "-m", "scripts.check_harness", "tests/test_eval_harness.py"],
                           cwd=HERE, capture_output=True, text=True, timeout=600)
        caught = r.stdout
    m = re.search(r"Planted bugs caught: (\d+) of (\d+)", caught)
    gate = read_json_text(run_py(GATE_CODE)) if (HERE / "config" / "eval_thresholds.json").exists() else {}
    edge = read_json(HERE / "eval" / "edge_cases.json").get("questions", [])
    policy = read(HERE / "docs" / "eval_failure_policy.md")
    flow = read(HERE / ".github" / "workflows" / "eval.yml")
    return [
        ("Challenge D: tests/test_eval_harness.py catches every planted bug",
         m is not None and m.group(1) == m.group(2)),
        ("Challenge G: faithfulness pass mark is 0.85 or higher", (gate.get("floor") or 0) >= 0.85),
        ("Challenge G: the gate passes on your prompt", gate.get("own") == 0),
        ("Challenge G: the gate fails on the tidy prompt", (gate.get("tidy") or 0) > 0),
        ("Challenge G: 5 or more edge cases in eval/edge_cases.json", len(edge) >= 5),
        ("Challenge G: docs/eval_failure_policy.md says who does what (60+ words)", len(policy.split()) >= 60),
        ("Challenge G: .github/workflows/eval.yml runs the gate", "eval_gate" in flow),
    ]


def read_json_text(text):
    try:
        return json.loads(text)
    except ValueError:
        return {}


# ---------- Stretch checks ----------
def stretch_checks():
    parts = sections(read(RESULTS))
    s1, s2, s3 = (find(parts, k) for k in ("S1", "S2", "S3"))
    code = " ".join(read(p) for p in (HERE / "stretch").glob("*.py")) if (HERE / "stretch").is_dir() else ""
    runs = set(int(n) for n in re.findall(r"noisy:(\d+)", s2))
    for ln in s2.splitlines():
        cells = [c for c in re.split(r"[|\s]+", ln.strip()) if c]
        if cells and cells[0].isdigit() and re.search(r"\d\.\d", ln):
            runs.add(int(cells[0]))
    return [
        ("S1 flipped rules: a check in stretch/ and an S1 section in RESULTS.md that names G01",
         bool(code) and "G01" in s1 and len(s1.split()) >= 30),
        ("S2 gate you can trust: an S2 section in RESULTS.md with a row for runs 1 to 10",
         set(range(1, 11)) <= runs and len(s2.split()) >= 30),
        ("S3 the real bill: an S3 section in RESULTS.md with a cost per month for 2 models",
         len(re.findall(r"\$\s*\d", s3)) >= 2 and "month" in s3.lower() and len(s3.split()) >= 30),
    ]


lab = Lab(name=NAME, day=20, title="Day 20 - RAG evals, traces and the eval gate")

# ---------- BASIC: Challenges A, B, C ----------
what = "Challenges A, B and C: golden set checks, the three scores, traces, your negative questions and labels"
t_passed, t_total = run_tests(BASIC_TESTS)
checks = basic_checks()
c_ok = sum(1 for _, good in checks if good)
passed, total = t_passed + c_ok, t_total + len(checks)
print(f"basic     {passed}/{total} passed  ({what})")
print(f"          tests {t_passed}/{t_total}")
for name, good in checks:
    print(f"          {'OK     ' if good else 'NOT YET'} {name}")
lab.level("basic", done=(t_total > 0 and passed == total),
          output={"what": what, "passed": passed, "total": total, "tests": [t_passed, t_total],
                  "checks": {name: good for name, good in checks}},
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

# ---------- CHALLENGE: Challenge D + Challenge G + capstone ----------
what = "Challenge D (reviewed harness) + Challenge G (eval gate) + capstone (a trace for every live answer)"
print("challenge running the harness checker and the gate twice: about 30 seconds ...")
t_passed, t_total = run_tests(CHALLENGE_TESTS)
checks = challenge_checks()
c_ok = sum(1 for _, good in checks if good)
passed, total = t_passed + c_ok, t_total + len(checks)
print(f"challenge {passed}/{total} passed  ({what})")
print(f"          tests {t_passed}/{t_total}")
for name, good in checks:
    print(f"          {'OK     ' if good else 'NOT YET'} {name}")
lab.level("challenge", done=(t_total > 0 and passed == total),
          output={"what": what, "passed": passed, "total": total, "tests": [t_passed, t_total],
                  "checks": {name: good for name, good in checks}},
          tests=(passed, total), tries=tries)

saved = lab.save(hints_used=HINTS_USED, confidence=CONFIDENCE, learned=LEARNED)

# devpro.py push looks in Downloads, so put a copy there too (next to your quiz result).
downloads = Path.home() / "Downloads"
if saved and downloads.is_dir() and Path(saved).resolve().parent != downloads.resolve():
    shutil.copy(saved, downloads)
    print(f"Copied to {downloads}")
