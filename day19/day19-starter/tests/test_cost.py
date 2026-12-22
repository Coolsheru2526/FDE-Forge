"""Challenge 1 acceptance tests: the cost calculator. Do not edit."""
import pytest

from app.cost import cost_per_1000, fits_context, monthly_cost, query_cost


def test_c1a_sonnet():
    # 1,000 in x $2/M + 100 out x $10/M = 0.002 + 0.001
    assert query_cost(1000, 100, "claude-sonnet-5-5") == pytest.approx(0.003)


def test_c1a_haiku():
    # 1,000 x $0.10/M + 100 x $0.50/M = 0.0001 + 0.00005
    assert query_cost(1000, 100, "claude-haiku-5-5") == pytest.approx(0.00015)


def test_c1a_unknown_model():
    with pytest.raises(ValueError):
        query_cost(1000, 100, "gpt-imaginary")


def test_c1b_per_1000():
    assert cost_per_1000(1000, 100, "claude-sonnet-5-5") == 3.0
    assert cost_per_1000(1000, 100, "claude-opus-5-5") == 6.0


def test_c1c_monthly():
    assert monthly_cost(0.003, 10_000) == 900.0
    assert monthly_cost(0.003, 10_000, days=31) == 930.0


def test_c1d_small_local_model():
    assert fits_context(3500, 500, "ollama-local") is True   # 4,000 <= 4,096
    assert fits_context(3800, 500, "ollama-local") is False  # 4,300 >  4,096


def test_c1d_exact_limit_fits():
    assert fits_context(900_000, 100_000, "claude-sonnet-5-5") is True


def test_c1d_unknown_model():
    with pytest.raises(ValueError):
        fits_context(10, 10, "gpt-imaginary")
