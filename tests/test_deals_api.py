"""API tests for /cheapest-shops/api endpoint."""
from app.services.price_service import upsert_shop_price


def test_cheapest_shops_json_api(client, sample_world):
    v = sample_world["var_1kg"]
    upsert_shop_price(sample_world["shop_a"].id, v.id, 66.0, sample_world["owner"].id)
    upsert_shop_price(sample_world["shop_b"].id, v.id, 60.0, sample_world["owner"].id)
    res = client.get("/cheapest-shops/api?q=Masoori")
    assert res.status_code == 200
    payload = res.get_json()
    assert payload["count"] == 1
    assert payload["deals"][0]["lowest_price"] == 60.0
    assert payload["deals"][0]["max_savings"] == 6.0
