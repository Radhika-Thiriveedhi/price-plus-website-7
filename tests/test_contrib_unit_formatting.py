"""Unit formatting tests for formatted unit price labels."""
from app.utils.currency import format_unit_rate


def test_format_unit_rate_suffix():
    text = format_unit_rate(40.0, 0.5, "kg", "INR")
    assert text.endswith("/kg") and "80.00" in text
