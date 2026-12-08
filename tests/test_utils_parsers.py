"""Unit tests for app.utils.parsers."""
from app.utils.parsers import clamp, paginate_sequence, parse_iso_date, safe_float, safe_int


def test_safe_number_parsers_and_clamp():
    assert safe_int(" 42 ") == 42
    assert safe_int("abc", default=-1) == -1
    assert safe_float("19.75") == 19.75
    assert safe_float(None, default=5.5) == 5.5
    assert clamp(150, 0, 100) == 100
    assert clamp(-5, 0, 100) == 0


def test_parse_iso_date_and_pagination():
    dt = parse_iso_date("2026-12-08")
    assert dt is not None and dt.year == 2026 and dt.month == 12
    assert parse_iso_date("not-a-date") is None

    page1 = paginate_sequence(list(range(25)), page=1, per_page=10)
    assert page1["items"] == list(range(10))
    assert page1["total_pages"] == 3
    assert page1["has_next"] is True and page1["has_prev"] is False
    page3 = paginate_sequence(list(range(25)), page=99, per_page=10)
    assert page3["page"] == 3
    assert page3["items"] == [20, 21, 22, 23, 24]
