"""Unit tests for currency formatting, normalization, and savings math."""
from app.utils.currency import (
    calculate_unit_price,
    compare_unit_value,
    compute_savings_metrics,
    format_currency,
    normalize_quantity_to_base,
)


def test_currency_normalization_and_unit_pricing():
    qty, base = normalize_quantity_to_base(500, "g")
    assert qty == 0.5 and base == "kg"
    assert format_currency(1234.5, "INR").endswith("1,234.50")
    info = calculate_unit_price(35.0, 0.5, "kg", "INR")
    assert info["unit_price"] == 70.0


def test_savings_metrics_and_unit_comparison():
    sav = compute_savings_metrics(100.0, 82.0)
    assert sav == {"savings": 18.0, "savings_pct": 18.0, "is_discount": True}
    cmp_res = compare_unit_value(64.0, 80.0)
    assert cmp_res == {"cheaper": "a", "pct_diff": 20.0}
