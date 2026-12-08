"""Unit tests for triggered watchlist digest helper."""
from app.services.price_service import upsert_shop_price
from app.services.watchlist_service import add_or_update_watchlist, get_triggered_watchlist_alerts


def test_triggered_watchlist_digest_filters_met_targets(sample_world):
    cust = sample_world["cust1"]
    owner = sample_world["owner"]
    upsert_shop_price(sample_world["shop_a"].id, sample_world["var_1kg"].id, 58.0, owner.id)
    upsert_shop_price(sample_world["shop_a"].id, sample_world["var_500g"].id, 45.0, owner.id)

    add_or_update_watchlist(cust.id, sample_world["var_1kg"].id, target_price=60.0)
    add_or_update_watchlist(cust.id, sample_world["var_500g"].id, target_price=40.0)

    triggered = get_triggered_watchlist_alerts(cust.id)
    assert len(triggered) == 1
    assert triggered[0]["variant"].id == sample_world["var_1kg"].id
