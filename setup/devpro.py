#!/usr/bin/env python3
"""Tredence GenAI Nov26 lab tool — submit your daily lab to the Readiness Arena.

  python devpro.py setup            one time: save the hub URL and your token
  python devpro.py submit 5         zip the current folder and submit it as the Day 5 lab
  python devpro.py submit 5 labs/day05   submit a specific folder
  python devpro.py status           see your scores and AI feedback
  python devpro.py init 5           create labs/day05 with the standard folder layout
  python devpro.py push             send today's lab JSON files (name_dNN_html.json / name_dNN_python.json)
  python devpro.py push 9           send Day 9's JSON files

Only Python's standard library is used — nothing to pip install.
Your .env file, virtual environments, .git and big data files are never uploaded.
"""
import io
import json
import shutil
import os
import sys
import time
import urllib.error
import urllib.request
import uuid
import zipfile
from pathlib import Path

CONF = Path.home() / ".devpro.json"
SKIP_DIRS = {".git", ".venv", "venv", "env", "__pycache__", "node_modules", ".ipynb_checkpoints", ".mypy_cache",
             ".pytest_cache", ".ruff_cache", "mlruns", "wandb", ".idea", ".vscode", "chroma_db", "faiss_index"}
SKIP_FILES = {".env", ".DS_Store"}
SKIP_EXT = {".pyc", ".pt", ".pth", ".bin", ".safetensors", ".gguf", ".onnx", ".pkl", ".joblib", ".zip", ".tar", ".gz", ".parquet", ".db", ".sqlite"}
MAX_FILE_MB = 3
MAX_ZIP_MB = 14


def load_conf():
    if CONF.exists():
        return json.loads(CONF.read_text())
    return {}


def request(method, path, conf, body=None, headers=None):
    url = conf["hub"].rstrip("/") + path
    req = urllib.request.Request(url, data=body, method=method, headers={"X-Forge-Token": conf["token"], **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        try:
            msg = json.loads(e.read().decode()).get("detail")
        except Exception:
            msg = e.reason
        sys.exit(f"✗ Hub said: {msg}")
    except urllib.error.URLError as e:
        sys.exit(f"✗ Cannot reach {conf['hub']} ({e.reason}). Check the URL and your network.")


DEFAULT_HUB = "https://devpro-training.centralindia.cloudapp.azure.com/arena"
GENAI = Path.home() / "genai"
DASH = GENAI / "dashboard"


def make_folders():
    """Standard layout: ~/genai/dashboard (devpro.py, forge_save.py) and ~/genai/dayNN (the trainer's lab files)."""
    DASH.mkdir(parents=True, exist_ok=True)
    here = Path(__file__).resolve().parent
    for f in ("devpro.py", "forge_save.py"):
        src = here / f
        if src.exists() and src.resolve() != (DASH / f).resolve():
            shutil.copy2(src, DASH / f)


def setup():
    conf = load_conf()
    default = conf.get("hub") or DEFAULT_HUB
    hub = input(f"Hub URL (press Enter for {default}): ").strip() or default
    token = input("Your participant token (FRG-...): ").strip() or conf.get("token", "")
    if not hub.startswith("http"):
        hub = "https://" + hub
    conf = {"hub": hub, "token": token}
    me = request("GET", "/api/me", conf)
    CONF.write_text(json.dumps(conf))
    print(f"✓ Hello {me['summary']['name']}. You're set up.")
    try:
        make_folders()
        print(f"✓ Your folders are ready:\n    {DASH}   ← devpro.py and forge_save.py (run push from here)"
              f"\n    {GENAI / 'day13'}, {GENAI / 'day14'} …   ← put each day's lab files here")
    except OSError as e:
        print(f"(Could not create {DASH}: {e}. You can still push from this folder.)")


def build_zip(folder: Path):
    buf = io.BytesIO()
    added, skipped = 0, []
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for root, dirs, files in os.walk(folder):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
            for f in files:
                p = Path(root) / f
                rel = p.relative_to(folder)
                if f in SKIP_FILES or p.suffix.lower() in SKIP_EXT:
                    if f == ".env":
                        skipped.append(f"{rel} (secrets stay on your laptop)")
                    continue
                if p.stat().st_size > MAX_FILE_MB * 1024 * 1024:
                    skipped.append(f"{rel} ({p.stat().st_size // (1024 * 1024)} MB — too big, data files are not needed)")
                    continue
                z.write(p, rel.as_posix())
                added += 1
    data = buf.getvalue()
    if len(data) > MAX_ZIP_MB * 1024 * 1024:
        sys.exit(f"✗ Zip is {len(data) // (1024 * 1024)} MB. Remove data/output files over a few MB and try again.")
    return data, added, skipped


def submit(day, folder):
    conf = load_conf()
    if not conf:
        sys.exit("Run `python devpro.py setup` first.")
    folder = Path(folder).resolve()
    if not folder.is_dir():
        sys.exit(f"✗ Folder not found: {folder}")
    data, added, skipped = build_zip(folder)
    if not added:
        sys.exit("✗ No files to submit in " + str(folder))
    print(f"Packing {added} files from {folder}")
    for s in skipped[:10]:
        print("  skipped:", s)
    boundary = uuid.uuid4().hex
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"day\"\r\n\r\n{day}\r\n"
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"day{day}.zip\"\r\n"
            f"Content-Type: application/zip\r\n\r\n").encode() + data + f"\r\n--{boundary}--\r\n".encode()
    r = request("POST", "/api/submit", conf, body, {"Content-Type": f"multipart/form-data; boundary={boundary}"})
    print(f"✓ Day {day} lab submitted ({'on time' if r['on_time'] else 'late'}). Evaluating…")
    for _ in range(18):
        time.sleep(5)
        me = request("GET", "/api/me", conf)
        sub = me["submissions"].get(str(day))
        if sub and sub["id"] == r["submission"] and sub["status"] in ("done", "error"):
            show_day(day, sub)
            print(f"\nOpen the dashboard: {conf['hub']}/#/p/{me['summary']['id']}")
            return
    print("Still evaluating — run `python devpro.py status` in a minute.")


def show_day(day, sub):
    if sub["status"] == "error":
        print(f"✗ Day {day}: {sub['feedback']}")
        return
    print(f"\nDay {day}: {sub['score']:.0f}/100" + (f"  · stretch {sub['stretch']:.0f}" if sub.get("stretch") else ""))
    for c in sub.get("criteria") or []:
        print(f"   {c['name']}: {c['score']}")
    if sub.get("feedback"):
        print("   " + sub["feedback"])
    for f in sub.get("flags") or []:
        print("   ⚠", f.get("type"), f.get("detail"))


def init(day):
    d = Path("labs") / f"day{day:02d}"
    for sub in ("src", "output", "stretch"):
        (d / sub).mkdir(parents=True, exist_ok=True)
    files = {
        "README.md": f"# Day {day} lab\n\n## What I built\n\n## How I ran it\n\n## Result\n\n## What I would improve\n",
        "prompt_log.md": "# Prompt log\n\n| # | Tool (Copilot/LLM) | Prompt | Kept / changed and why |\n|---|---|---|---|\n",
        "output/result.json": json.dumps({
            "lab_id": f"d{day:02d}",
            "tasks": [{"id": "t1", "name": "", "status": "done | partial | not done", "evidence": "output/<file>"}],
            "metrics": {},
            "stretch": {"attempted": False, "summary": ""},
            "notes": ""}, indent=2),
        "stretch/README.md": "# Stretch task\n\n(Leave empty if not attempted)\n",
    }
    for name, text in files.items():
        f = d / name
        if not f.exists():
            f.write_text(text, encoding="utf-8")
    print(f"✓ Created {d}. Put code in src/, outputs in output/, fill result.json, then:")
    print(f"  python devpro.py submit {day} {d.as_posix()}")


def find_lab_jsons(extra=None):
    """Lab JSON files in this folder, in ~/genai (all day folders) and in Downloads; newest file per (day, type) wins."""
    roots = [Path(extra)] if extra else [Path.cwd(), GENAI, Path.home() / "Downloads"]
    roots = [r for i, r in enumerate(roots) if r.exists() and r.resolve() not in [x.resolve() for x in roots[:i] if x.exists()]]
    best = {}
    for root in roots:
        if not root.is_dir():
            continue
        depth_ok = lambda p: len(p.relative_to(root).parts) <= 4
        for p in root.rglob("*.json") if root in (Path.cwd(), GENAI) or extra else root.glob("*.json"):
            if any(part in SKIP_DIRS for part in p.parts) or not depth_ok(p) or p.stat().st_size > 2_000_000:
                continue
            try:
                d = json.loads(p.read_text(encoding="utf-8"))
            except Exception:
                continue
            if isinstance(d, dict) and d.get("type") in ("html", "python") and str(d.get("day", "")).isdigit():
                key = (int(d["day"]), d["type"])
                if key not in best or p.stat().st_mtime > best[key].stat().st_mtime:
                    best[key] = p
    return best


def push(day=None, folder=None):
    conf = load_conf()
    if not conf:
        sys.exit("Run `python devpro.py setup` first.")
    found = find_lab_jsons(folder)
    if not found:
        sys.exit("✗ No lab JSON files found here or in Downloads (expected e.g. anil_d09_html.json, anil_d09_python.json).")
    days = sorted({k[0] for k in found})
    day = day or days[-1]
    files = {t: p for (d, t), p in found.items() if d == day}
    if not files:
        sys.exit(f"✗ No JSON files for Day {day}. Found days: {', '.join(map(str, days))}")
    for t in ("html", "python"):
        print(f"  {t:6} {files[t] if t in files else '— missing (counts as 0 for that part)'}")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for t, p in files.items():
            z.write(p, p.name)
    data = buf.getvalue()
    boundary = uuid.uuid4().hex
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"day\"\r\n\r\n{day}\r\n"
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"day{day}.zip\"\r\n"
            f"Content-Type: application/zip\r\n\r\n").encode() + data + f"\r\n--{boundary}--\r\n".encode()
    r = request("POST", "/api/submit", conf, body, {"Content-Type": f"multipart/form-data; boundary={boundary}"})
    print(f"✓ Day {day} pushed ({'on time' if r['on_time'] else 'late'}). AI is scoring…")
    for _ in range(18):
        time.sleep(5)
        me = request("GET", "/api/me", conf)
        sub = me["submissions"].get(str(day))
        if sub and sub["id"] == r["submission"] and sub["status"] in ("done", "error"):
            show_day(day, sub)
            print(f"\nSee the leaderboard: {conf['hub']}/")
            return
    print("Still scoring — run `python devpro.py status` in a minute.")


def status():
    conf = load_conf()
    if not conf:
        sys.exit("Run `python devpro.py setup` first.")
    me = request("GET", "/api/me", conf)
    s = me["summary"]
    print(f"{s['name']} · Team {s['team']} · Rank {s['rank']}")
    print(f"Readiness {s['readiness']}% {s['tier']['icon']} {s['tier']['name']} · L{s['level']['level']} {s['level']['name']} · {s['xp']} XP · streak {s['streak']}")
    print(f"Labs {s['labs_submitted']}/{s['labs_due']} · badges: {' '.join(b['icon'] for b in s['badges']) or '—'}")
    for day in sorted(me["submissions"], key=int, reverse=True)[:5]:
        show_day(day, me["submissions"][day])


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help", "help"):
        print(__doc__)
    elif a[0] == "setup":
        setup()
    elif a[0] == "submit" and len(a) >= 2:
        submit(int(a[1]), a[2] if len(a) > 2 else ".")
    elif a[0] == "status":
        status()
    elif a[0] == "push":
        push(int(a[1]) if len(a) > 1 and a[1].isdigit() else None, a[2] if len(a) > 2 else None)
    elif a[0] == "init" and len(a) >= 2:
        init(int(a[1]))
    else:
        print(__doc__)
