from datetime import timedelta

from app.services.price_history_service import get_variant_price_history
from app.services.price_service import upsert_shop_price
from app.utils.date_helpers import utcnow


def test_price_history_records_and_renders_page(client, sample_world):
    now = utcnow()
    owner = sample_world["owner"]
    shop_a = sample_world["shop_a"]
    var_1kg = sample_world["var_1kg"]

    upsert_shop_price(shop_a.id, var_1kg.id, 68.0, owner.id, last_updated_at=now - timedelta(days=10))
    upsert_shop_price(shop_a.id, var_1kg.id, 64.0, owner.id, last_updated_at=now - timedelta(days=4))
    upsert_shop_price(shop_a.id, var_1kg.id, 62.0, owner.id, last_updated_at=now)

    hist = get_variant_price_history(var_1kg.id)
    assert hist["stats"]["count"] == 3
    assert hist["stats"]["min_price"] == 62.0
    assert hist["stats"]["max_price"] == 68.0
    assert hist["stats"]["latest_change"] == -2.0

    res = client.get(f"/price-history/{var_1kg.id}")
    assert res.status_code == 200
    assert b"Price History" in res.data

    json_res = client.get(f"/price-history/{var_1kg.id}/data")
    assert json_res.status_code == 200
    assert json_res.get_json()["stats"]["min_price"] == 62.0
