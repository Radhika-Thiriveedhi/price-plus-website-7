"""Tests for safe export filename generation."""
from app.utils.validators import build_export_filename


def test_build_export_filename_strips_unsafe_chars():
    assert build_export_filename("../../comparison", 12, "csv") == "comparison_12.csv"
    assert build_export_filename("price history", 5) == "price_history_5.csv"
