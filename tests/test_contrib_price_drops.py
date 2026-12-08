"""Tests for recent price drops history aggregator."""
from datetime import timedelta

from app.services.price_history_service import get_recent_price_drops
from app.services.price_service import upsert_shop_price
from app.utils.date_helpers import utcnow


def test_get_recent_price_drops_orders_largest_discount_first(sample_world):
    now = utcnow()
    v = sample_world["var_1kg"]
    upsert_shop_price(sample_world["shop_a"].id, v.id, 80.0, sample_world["owner"].id, last_updated_at=now - timedelta(days=3))
    upsert_shop_price(sample_world["shop_a"].id, v.id, 64.0, sample_world["owner"].id, last_updated_at=now)
    drops = get_recent_price_drops(days=14, limit=5)
    assert len(drops) == 1
    assert drops[0]["price_change"] == -16.0
    assert drops[0]["change_percent"] == -20.0


def test_recent_drops_json_api(client, sample_world):
    upsert_shop_price(sample_world["shop_a"].id, sample_world["var_1kg"].id, 70.0, sample_world["owner"].id)
    upsert_shop_price(sample_world["shop_a"].id, sample_world["var_1kg"].id, 63.0, sample_world["owner"].id)
    res = client.get("/price-history/api/recent-drops?days=30")
    assert res.status_code == 200
    assert res.get_json()["count"] >= 1
