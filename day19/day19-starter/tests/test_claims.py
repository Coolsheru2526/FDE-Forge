"""Day 8: tests for the given claim checker (src/claims.py). These pass from the start."""
from src import claims


def test_cause_words_found():
    hits = claims.cause_words("Promos caused a rise.\nSales went up due to Promo2.")
    assert [w for _, w in hits] == ["caused", "due to"]


def test_association_words_pass():
    assert claims.cause_words("Promo days are associated with 34% higher sales.") == []


def test_writeup_needs_numbers():
    text = "## Q1 a\nHigher on promo days.\n## Q2 b\n12%\n"
    problems = claims.check_writeup(text)
    assert "Q1: no number from your tables" in problems
    assert "missing section: ## Q3" in problems
