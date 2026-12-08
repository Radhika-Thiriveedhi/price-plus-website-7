"""Tests for runtime freshness and community vote threshold config overrides."""
from datetime import timedelta

from app.utils.date_helpers import get_price_freshness, utcnow


def test_dynamic_freshness_threshold_overrides(app):
    now = utcnow()
    app.config["FRESHNESS_RECENT_DAYS"] = 1
    app.config["FRESHNESS_NEEDS_CONFIRMATION_DAYS"] = 2
    with app.app_context():
        assert get_price_freshness(now - timedelta(days=1), now)["tier"] == "recent"
        assert get_price_freshness(now - timedelta(days=2), now)["tier"] == "needs_confirmation"
        assert get_price_freshness(now - timedelta(days=3), now)["is_stale"] is True
