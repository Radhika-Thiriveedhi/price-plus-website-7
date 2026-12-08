"""Unit tests for date freshness and relative formatting."""
from datetime import timedelta

from app.utils.date_helpers import (
    format_relative_time,
    get_price_freshness,
    summarize_freshness_tiers,
    utcnow,
)


def test_freshness_bucket_summarizer_and_relative_time():
    ref = utcnow()
    stamps = [ref, ref - timedelta(days=2), ref - timedelta(days=5), ref - timedelta(days=11), None]
    summary = summarize_freshness_tiers(stamps, now=ref)
    assert summary == {"recent": 2, "needs_confirmation": 1, "stale": 1, "total": 4}
    assert format_relative_time(ref) == "Just now"
    assert format_relative_time(ref - timedelta(days=1, hours=1)) == "Yesterday"
    assert get_price_freshness(ref - timedelta(days=8), ref)["is_stale"] is True
