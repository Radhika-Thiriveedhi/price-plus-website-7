"""Tests for watchlist drop-alert counter helper."""
from app.services.watchlist_service import add_or_update_watchlist, count_active_price_alerts


def test_count_active_price_alerts(sample_world):
    uid = sample_world["cust1"].id
    add_or_update_watchlist(uid, sample_world["var_1kg"].id, notify_on_drop=True)
    add_or_update_watchlist(uid, sample_world["var_500g"].id, notify_on_drop=False)
    assert count_active_price_alerts(uid) == 1


def test_notification_unread_counter_after_drop_alert(sample_world):
    from app.services.price_service import upsert_shop_price

    cust = sample_world["cust2"]
    upsert_shop_price(sample_world["shop_a"].id, sample_world["var_1kg"].id, 70.0, sample_world["owner"].id)
    add_or_update_watchlist(cust.id, sample_world["var_1kg"].id, target_price=65.0)
    assert cust.unread_notifications_count == 0
    upsert_shop_price(sample_world["shop_a"].id, sample_world["var_1kg"].id, 62.0, sample_world["owner"].id)
    assert cust.unread_notifications_count >= 1


def test_watchlist_alert_respects_user_preference_opt_out(sample_world):
    from app.services.price_service import upsert_shop_price

    cust1 = sample_world["cust1"]
    cust1.customer_profile.notify_price_drops = False
    add_or_update_watchlist(cust1.id, sample_world["var_1kg"].id, target_price=70.0)
    before = cust1.unread_notifications_count
    upsert_shop_price(sample_world["shop_a"].id, sample_world["var_1kg"].id, 55.0, sample_world["owner"].id)
    assert cust1.unread_notifications_count == before
