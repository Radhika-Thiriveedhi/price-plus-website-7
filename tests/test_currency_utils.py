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


def test_multi_currency_symbols_and_zero_division_safety():
    from app.utils.currency import get_currency_symbol

    assert get_currency_symbol("USD") == "$"
    assert get_currency_symbol("EUR") == "€"
    assert get_currency_symbol("GBP") == "£"
    info = calculate_unit_price(50.0, 0.0, "kg", "INR")
    assert info["unit_price"] == 50.0


def test_compare_unit_value_tie_and_b_cheaper():
    tie = compare_unit_value(50.0, 50.0)
    assert tie["cheaper"] == "equal" and tie["pct_diff"] == 0.0
    b_win = compare_unit_value(100.0, 75.0)
    assert b_win == {"cheaper": "b", "pct_diff": 25.0}
