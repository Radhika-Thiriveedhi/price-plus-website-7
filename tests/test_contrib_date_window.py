"""Tests for is_within_days freshness boundary predicate."""
from datetime import timedelta

from app.utils.date_helpers import is_within_days, utcnow


def test_is_within_days_boundaries():
    ref = utcnow()
    assert is_within_days(ref - timedelta(days=3), 3, ref) is True
    assert is_within_days(ref - timedelta(days=4), 3, ref) is False
    assert is_within_days(None, 3, ref) is False
