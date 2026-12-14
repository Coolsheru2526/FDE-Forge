"""Challenge 2 acceptance tests: the client's two routing rules. Do not edit."""
import json
from pathlib import Path

from app.cost import monthly_cost, query_cost
from app.cost_report import traffic
from app.routing import BUDGET_PER_MONTH, CHEAP_MODEL, QUESTIONS_PER_DAY, STRONG_MODEL, route_model

ROOT = Path(__file__).parent.parent
LABELS = json.loads((ROOT / "eval" / "routing_labels.json").read_text(encoding="utf-8"))


def test_c2_returns_a_known_model():
    for row in LABELS:
        assert route_model(row["question"]) in (CHEAP_MODEL, STRONG_MODEL)


def test_c2_rule1_strong_questions_go_strong():
    missed = [row["id"] for row in LABELS if row["needs"] == "strong" and route_model(row["question"]) != STRONG_MODEL]
    assert missed == [], f"These need the strong model: {missed}"


def test_c2_rule2_under_budget():
    rows = traffic(ROOT / "prompts" / "grounded_answer.md")
    per_q = sum(query_cost(i, o, route_model(q)) for q, i, o in rows) / len(rows)
    month = monthly_cost(per_q, QUESTIONS_PER_DAY)
    assert month < BUDGET_PER_MONTH, f"${month} a month is over the ${BUDGET_PER_MONTH} budget"
