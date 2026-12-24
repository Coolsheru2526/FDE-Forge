"""Day 17. Given: do not edit. Tell the client what changed between two versions of their promo rules.

  python -m scripts.rule_changes

Writes results/rule_changes.md and prints which old file the pipeline now drops.
"""
from __future__ import annotations

from pathlib import Path

from rag.loaders import load_all
from rag.versions import changed_sections, drop_superseded

OLD, NEW = "promo_rules_2014.md", "promo_rules_2015.md"
OUT = Path("results/rule_changes.md")


def main() -> None:
    docs = load_all()
    _, dropped = drop_superseded(docs)
    print(f"Dropped from answers: {', '.join(dropped) if dropped else 'none'}")
    changes = changed_sections(docs, OLD, NEW)
    lines = [f"# What changed: {OLD} -> {NEW}", "", f"{len(changes)} sections changed.", ""]
    for c in changes:
        lines += [f"## {c['section']}", f"- 2014: {c['old'] or '(not in this version)'}",
                  f"- 2015: {c['new'] or '(removed)'}", ""]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"{len(changes)} sections changed. Written to {OUT.as_posix()}")
    for c in changes:
        print(f"  - {c['section']}")


if __name__ == "__main__":
    main()
