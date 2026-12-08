"""Unit tests for per-shop price swing analytics."""
from datetime import timedelta

from app.services.price_history_service import get_shop_price_volatility
from app.services.price_service import upsert_shop_price
from app.utils.date_helpers import utcnow


def test_shop_price_volatility_calculation(sample_world):
    now = utcnow()
    v = sample_world["var_1kg"]
    upsert_shop_price(sample_world["shop_a"].id, v.id, 72.0, sample_world["owner"].id, last_updated_at=now - timedelta(days=5))
    upsert_shop_price(sample_world["shop_a"].id, v.id, 60.0, sample_world["owner"].id, last_updated_at=now)
    swing = get_shop_price_volatility(v.id)
    assert len(swing) == 1 and swing[0]["swing"] == 12.0
    assert get_shop_price_volatility(999999) == []
