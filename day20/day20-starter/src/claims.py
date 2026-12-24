"""Day 8: check a write-up for cause words and missing parts. Given code: do not change.

Run:  python -m src.claims results/promo_writeup.md
      python -m src.claims results/insight_pack.md
The client's rule: report promotion results as associations, not causes.
"""
import re
import sys
from pathlib import Path

# Words that claim a cause. Write "is associated with", "goes with" or "is higher on" instead.
CAUSE_WORDS = [
    r"\bcaus\w*", r"\bbecause of\b", r"\bdue to\b", r"\blead(?:s)? to\b", r"\bled to\b",
    r"\bdriv(?:e|es|en|ing)\b", r"\bdrove\b", r"\bboost\w*", r"\bresult(?:s|ed)? in\b",
    r"\bincrease(?:s|d)? sales\b", r"\bmakes? (?:customers|people|sales)\b", r"\bthanks to\b",
]

WRITEUP_PARTS = ["Q1", "Q2", "Q3", "Q4", "Insight A", "Insight B", "Insight C"]
PACK_FIELDS = ["Finding:", "Number:", "Chart:", "Action:"]


def cause_words(text: str) -> list[tuple[int, str]]:
    """Return (line number, matched words) for every cause word in the text."""
    hits = []
    for n, line in enumerate(text.splitlines(), start=1):
        if line.lstrip().startswith(">"):
            continue  # quoted instructions in the template are not your words
        for pat in CAUSE_WORDS:
            for m in re.finditer(pat, line, flags=re.IGNORECASE):
                hits.append((n, m.group(0)))
    return hits


def sections(text: str) -> dict[str, str]:
    """Split the text on '## ' headings. Key = heading text, value = the lines under it."""
    out, key = {}, None
    for line in text.splitlines():
        if line.startswith("## "):
            key = line[3:].strip()
            out[key] = ""
        elif key is not None and not line.lstrip().startswith(">"):
            out[key] += line + "\n"
    return out


def has_number(body: str) -> bool:
    return re.search(r"\d", body) is not None


def check_writeup(text: str) -> list[str]:
    """Problems in results/promo_writeup.md. An empty list means it passes."""
    secs = sections(text)
    problems = []
    for part in WRITEUP_PARTS:
        match = [k for k in secs if k.startswith(part)]
        if not match:
            problems.append(f"missing section: ## {part}")
        elif not has_number(secs[match[0]]):
            problems.append(f"{part}: no number from your tables")
    return problems


def check_pack(text: str, chart_dir: str = "results/charts") -> list[str]:
    """Problems in results/insight_pack.md. An empty list means it passes."""
    secs = sections(text)
    problems = []
    for i in range(1, 9):
        match = [k for k in secs if k.startswith(f"Insight {i}")]
        if not match:
            problems.append(f"missing section: ## Insight {i}")
            continue
        body = secs[match[0]]
        for field in PACK_FIELDS:
            line = next((ln for ln in body.splitlines() if ln.strip().startswith(field)), None)
            if line is None or not line.split(":", 1)[1].strip():
                problems.append(f"Insight {i}: '{field}' is empty")
        num = next((ln for ln in body.splitlines() if ln.strip().startswith("Number:")), "")
        if num and num.split(":", 1)[1].strip() and not has_number(num):
            problems.append(f"Insight {i}: 'Number:' has no number")
        chart = next((ln for ln in body.splitlines() if ln.strip().startswith("Chart:")), "")
        name = chart.split(":", 1)[1].strip() if ":" in chart else ""
        if name and not (Path(chart_dir) / name).exists():
            problems.append(f"Insight {i}: chart file not found: {chart_dir}/{name}")
    return problems


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    if not argv:
        print("usage: python -m src.claims <file.md>")
        return 2
    path = Path(argv[0])
    text = path.read_text(encoding="utf-8")
    is_pack = "insight_pack" in path.name
    problems = check_pack(text) if is_pack else check_writeup(text)
    hits = cause_words(text)
    print(f"Checked {path}")
    for n, w in hits:
        print(f"  line {n}: cause word '{w}'. Say it as an association.")
    for p in problems:
        print(f"  {p}")
    parts = "8 insights" if is_pack else "4 questions + 3 insights"
    print(f"Result: {len(hits)} cause words, {len(problems)} missing parts ({parts} expected)")
    print("PASS" if not hits and not problems else "NOT YET")
    return 0 if not hits and not problems else 1


if __name__ == "__main__":
    sys.exit(main())
