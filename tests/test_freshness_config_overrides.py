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


def test_stale_inclusion_override_in_comparison(app, sample_world):
    from app.services.comparison_service import get_variant_comparison
    from app.services.price_service import upsert_shop_price

    app.config["STALE_EXCLUDED_FROM_CHEAPEST"] = False
    now = utcnow()
    upsert_shop_price(
        sample_world["shop_a"].id,
        sample_world["var_1kg"].id,
        55.0,
        sample_world["owner"].id,
        last_updated_at=now - timedelta(days=15),
    )
    comp = get_variant_comparison(sample_world["var_1kg"].id)
    assert len(comp["eligible_rows"]) == 1
    assert comp["lowest_row"]["price"] == 55.0
