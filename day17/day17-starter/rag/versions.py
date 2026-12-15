"""Day 17, Challenge C: never answer from a rule the client has replaced.

The client keeps old versions on the shared drive, so promo_rules_2014.md and promo_rules_2015.md
both arrive. Files of one family share a name once the version is taken off the end.
"""
from __future__ import annotations

import re

VERSION_TAIL = re.compile(r"_(v?\d+(?:\.\d+)*)$")


def family(source: str) -> str:
    """Given. The file name without its version and extension.

    "promo_rules_2015.md" -> "promo_rules"   "sop_store_operations_v4.2.txt" -> "sop_store_operations"
    "kpi_definitions.md" -> "kpi_definitions"
    """
    stem = source.rsplit(".", 1)[0]
    return VERSION_TAIL.sub("", stem)


def version_key(version: str) -> tuple[int, ...]:
    """Given. A version as numbers, so they compare correctly: "4.10" -> (4, 10) is newer than "4.2" -> (4, 2)."""
    return tuple(int(part) for part in re.findall(r"\d+", version))


# ---------- Challenge C ----------

def drop_superseded(docs: list[dict]) -> tuple[list[dict], list[str]]:
    """C1. Keep only the newest version of each family. Return (kept documents, dropped file names).

    - Documents whose "version" is None are always kept.
    - In each family (family(source)), find the source with the highest version_key(version).
      Keep the documents of that source. Drop the documents of every other source in the family.
    - kept stays in the order given. dropped is the sorted list of dropped file names, each once.
    """
    raise NotImplementedError("C1: replace this line with your code")


def changed_sections(docs: list[dict], old_source: str, new_source: str) -> list[dict]:
    """C2. What changed between two versions of a file, section by section.

    Return one dict {"section", "old", "new"} for every section whose text differs:
    - sections of the old file, in order: old text, and the new text or None if the section is gone;
    - then sections only in the new file, in order: "old" is None.
    Sections with the same text in both files are left out.
    """
    raise NotImplementedError("C2: replace this line with your code")
