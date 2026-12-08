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



def test_price_history_trend_window_and_shop_filter(client, sample_world):
    now = utcnow()
    owner = sample_world["owner"]
    sa, sb = sample_world["shop_a"], sample_world["shop_b"]
    v = sample_world["var_1kg"]
    upsert_shop_price(sa.id, v.id, 70.0, owner.id, last_updated_at=now - timedelta(days=40))
    upsert_shop_price(sa.id, v.id, 64.0, owner.id, last_updated_at=now - timedelta(days=2))
    upsert_shop_price(sb.id, v.id, 60.0, owner.id, last_updated_at=now - timedelta(days=1))

    recent_only = get_variant_price_history(v.id, shop_id=sa.id, days=10)
    assert recent_only["stats"]["count"] == 1
    assert recent_only["stats"]["min_price"] == 64.0
    assert recent_only["stats"]["latest_direction"] == "down"



def test_price_history_trend_route_and_csv_export(client, sample_world):
    v = sample_world["var_1kg"]
    upsert_shop_price(sample_world["shop_a"].id, v.id, 65.0, sample_world["owner"].id)
    assert client.get(f"/price-history/{v.id}/trend").status_code == 200
    exp = client.get(f"/price-history/{v.id}/export")
    assert exp.status_code == 200
    assert b"Recorded Date" in exp.data
    assert client.get("/price-history/999999/data").status_code == 404
