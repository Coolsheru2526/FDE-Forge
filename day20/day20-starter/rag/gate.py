"""Day 20, Challenge G: the eval gate. A change that makes the assistant worse must not ship."""
from __future__ import annotations

METRICS = ("faithfulness", "relevance", "precision")


def check_gate(summary: dict, thresholds: dict, baseline: dict | None = None) -> list[str]:
    """Every reason this eval run must not ship. [] means the gate passes.

    summary    : this run (rag.evals.summarise)
    thresholds : config/eval_thresholds.json
    baseline   : the last approved run's summary (config/eval_baseline.json), or None
    """
    # Challenge G: your code goes here
    raise NotImplementedError("Challenge")
