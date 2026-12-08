"""Unit tests for compute_spread_summary."""
from app.services.comparison_service import compute_spread_summary


def test_compute_spread_summary_empty_and_populated():
    empty = compute_spread_summary([])
    assert empty["lowest_row"] is None and empty["max_savings"] == 0.0

    rows = [{"price": 80.0}, {"price": 100.0}, {"price": 90.0}]
    res = compute_spread_summary(rows)
    assert res["lowest_row"]["price"] == 80.0
    assert res["highest_row"]["price"] == 100.0
    assert res["average_price"] == 90.0
    assert res["max_savings"] == 20.0
    assert res["savings_percent"] == 20.0
