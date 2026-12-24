"""Day 11. Given: do not edit. Is each SKILL.md complete?

  python -m scripts.check_skills

Checks .github/skills/data-validation/SKILL.md and .github/skills/sql-quality-check/SKILL.md:
  1. Front matter (between two --- lines) with name (same as the folder), description,
     and metadata with version and owner.
  2. The sections "## When to use", "## Constraints", "## Steps" and "## Examples".
  3. Under Constraints, the three blocks "### Locked files", "### Forbidden" and "### Required tests",
     each with at least one "- " line.
  4. At least one example under "## Examples".
And docs/skill_review.md has a filled-in review for each skill (no ___ blanks left).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

SKILLS = ["data-validation", "sql-quality-check"]
REVIEW = Path("docs/skill_review.md")
SECTIONS = ["## When to use", "## Constraints", "## Steps", "## Examples"]
BLOCKS = ["### Locked files", "### Forbidden", "### Required tests"]


def front_matter(text: str) -> dict[str, str]:
    """The key: value lines between the first two --- lines (nested keys flattened)."""
    m = re.match(r"\s*---\s*\n(.*?)\n---\s*\n", text, re.S)
    if not m:
        return {}
    out = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            key, _, value = line.partition(":")
            out[key.strip()] = value.strip().strip('"').strip("'")
    return out


def block_lines(text: str, heading: str) -> list[str]:
    """The "- " lines under one heading, up to the next heading of the same or higher level."""
    level = heading.split()[0]
    m = re.search(re.escape(heading) + r"[^\n]*\n(.*?)(?=\n#{1," + str(len(level)) + r"} |\Z)", text, re.S)
    return [l for l in (m.group(1).splitlines() if m else []) if l.strip().startswith("- ")]


def skill_problems(name: str) -> list[str]:
    """What is missing from one SKILL.md."""
    path = Path(".github/skills") / name / "SKILL.md"
    if not path.exists():
        return [f"{path} does not exist"]
    text = path.read_text(encoding="utf-8")
    fm = front_matter(text)
    problems = []
    if fm.get("name") != name:
        problems.append(f"front matter name must be '{name}'")
    if len(fm.get("description", "")) < 30:
        problems.append("front matter description missing or shorter than 30 characters")
    if not re.fullmatch(r"\d+\.\d+\.\d+", fm.get("version", "")):
        problems.append("metadata version missing (write it like 1.0.0)")
    if not fm.get("owner"):
        problems.append("metadata owner missing")
    problems += [f"section missing: {s}" for s in SECTIONS if s not in text]
    for b in BLOCKS:
        if not block_lines(text, b):
            problems.append(f"constraint block missing or empty: {b}")
    if "## Examples" in text and len("".join(text.split("## Examples", 1)[1].split())) < 40:
        problems.append("no example under ## Examples")
    return problems


def review_problems() -> list[str]:
    """What is missing from docs/skill_review.md."""
    if not REVIEW.exists():
        return [f"{REVIEW} does not exist"]
    text = REVIEW.read_text(encoding="utf-8")
    problems = [f"{REVIEW}: no review for {s}" for s in SKILLS if s not in text]
    if "___" in text:
        problems.append(f"{REVIEW}: {text.count('___')} blank(s) ___ still to fill in")
    return problems


def main() -> None:
    total = 0
    for name in SKILLS:
        problems = skill_problems(name)
        print(f"{name}: {'OK' if not problems else str(len(problems)) + ' problem(s)'}")
        for p in problems:
            print(f"  - {p}")
        total += len(problems)
    problems = review_problems()
    print(f"Review record: {'OK' if not problems else str(len(problems)) + ' problem(s)'}")
    for p in problems:
        print(f"  - {p}")
    total += len(problems)
    print(f"Skill problems: {total}")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
