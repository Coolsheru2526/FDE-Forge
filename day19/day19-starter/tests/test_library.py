"""Challenge 1 deliverables: the template library and prompt_log.md. Do not edit."""
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
PARTS = ["## Role", "## Context", "## Task", "## Constraints", "## Examples", "## Output contract"]
NEEDED = {
    "explain_code.md": ["{file}", "{function}", "{lines}"],
    "debug_failing_test.md": ["{test_name}", "{error}", "{file}"],
    "generate_validator.md": ["{schema}", "{rules}", "{file}", "{function}"],
}


@pytest.mark.parametrize("name", sorted(NEEDED))
def test_k1_template_has_six_parts_and_placeholders(name):
    path = ROOT / "prompts" / "library" / name
    assert path.exists(), f"prompts/library/{name} is missing"
    text = path.read_text(encoding="utf-8")
    for part in PARTS:
        assert part in text, f"{name} has no '{part}' heading"
    for ph in NEEDED[name]:
        assert ph in text, f"{name} has no {ph} placeholder"


def test_k1_prompt_log_has_four_filled_rows():
    lines = (ROOT / "prompt_log.md").read_text(encoding="utf-8").splitlines()
    rows = [x for x in lines if x.startswith("| ") and x[2:3].isdigit()]
    filled = [r for r in rows if "(fill)" not in r and "(e.g." not in r and "(yes/no" not in r]
    assert len(filled) >= 4, f"prompt_log.md has {len(filled)} filled rows; need at least 4"
