"""Day 20 Challenge: acceptance tests for the eval gate. Given: do not edit."""
import json
from pathlib import Path

from rag.gate import check_gate

GOOD = {"faithfulness": 0.93, "relevance": 0.52, "precision": 0.85, "hallucinated": ["G02", "G12"],
        "wrong_refusals": ["E02"], "missed_refusals": ["G50"], "questions": 61, "must_refuse": 15, "refused_ok": 14}
RULES = {"faithfulness_min": 0.85, "hallucinated_max": 8, "relevance_min": 0.45, "precision_min": 0.8, "max_drop": 0.03}


def test_gate_passes_a_good_run():
    assert check_gate(GOOD, RULES) == []
    assert check_gate(GOOD, RULES, GOOD) == []


def test_gate_blocks_low_faithfulness():
    fails = check_gate({**GOOD, "faithfulness": 0.84}, RULES)
    assert fails == ["faithfulness 0.84 is below 0.85"]


def test_gate_blocks_too_many_made_up_answers():
    fails = check_gate({**GOOD, "hallucinated": [f"G{i:02d}" for i in range(9)]}, RULES)
    assert fails == ["made-up claims in 9 answers (most allowed 8)"]


def test_gate_blocks_a_drop_against_the_approved_run():
    fails = check_gate({**GOOD, "relevance": 0.48}, RULES, GOOD)
    assert fails == ["relevance dropped from 0.52 to 0.48 since the approved run"]
    assert check_gate({**GOOD, "relevance": 0.50}, RULES, GOOD) == []     # 0.02 is within max_drop


def test_gate_blocks_new_refusal_failures_only():
    now = {**GOOD, "missed_refusals": ["G50", "N03"], "wrong_refusals": ["E02", "G01"]}
    assert check_gate(now, RULES, GOOD) == ["new missed refusal: N03", "new wrong refusal: G01"]


def test_gate_none_score_fails_its_floor():
    assert check_gate({**GOOD, "precision": None}, RULES) == ["precision None is below 0.8"]


def test_thresholds_file_keeps_the_clients_number():
    rules = json.loads(Path("config/eval_thresholds.json").read_text(encoding="utf-8"))
    assert rules["faithfulness_min"] == 0.85


def test_negative_and_edge_sets_exist():
    for name, prefix, least in (("negative_set", "N", 5), ("edge_cases", "E", 5)):
        items = json.loads(Path(f"eval/{name}.json").read_text(encoding="utf-8"))["questions"]
        assert len(items) >= least and all(i["id"].startswith(prefix) for i in items)


def test_policy_and_workflow_exist():
    policy = Path("docs/eval_failure_policy.md").read_text(encoding="utf-8").lower()
    assert "when the gate fails" in policy and "known issues" in policy
    flow = Path(".github/workflows/eval.yml").read_text(encoding="utf-8")
    assert "python -m scripts.eval_gate" in flow
