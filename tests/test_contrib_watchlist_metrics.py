"""Tests for watchlist drop-alert counter helper."""
from app.services.watchlist_service import add_or_update_watchlist, count_active_price_alerts


def test_count_active_price_alerts(sample_world):
    uid = sample_world["cust1"].id
    add_or_update_watchlist(uid, sample_world["var_1kg"].id, notify_on_drop=True)
    add_or_update_watchlist(uid, sample_world["var_500g"].id, notify_on_drop=False)
    assert count_active_price_alerts(uid) == 1
