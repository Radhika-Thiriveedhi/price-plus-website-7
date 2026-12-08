"""Tests for CSV formula injection sanitization."""
from app.utils.validators import sanitize_csv_cell


def test_sanitize_csv_cell_prefixes_formula_triggers():
    assert sanitize_csv_cell("=CMD|'/C calc'!A0") == "'=CMD|'/C calc'!A0"
    assert sanitize_csv_cell("+1+2") == "'+1+2"
    assert sanitize_csv_cell("-10.00") == "'-10.00"
    assert sanitize_csv_cell("@SUM(A1:A2)") == "'@SUM(A1:A2)"
    assert sanitize_csv_cell("Normal Shop Name") == "Normal Shop Name"
    assert sanitize_csv_cell(None) == ""
