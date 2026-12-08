"""Contributor integration smoke covering shops, neighborhoods, and brands APIs."""
from app.services.price_service import upsert_shop_price


def test_shopkeeper_discovery_and_freshness_apis(client, sample_world):
    sa = sample_world["shop_a"]
    upsert_shop_price(sa.id, sample_world["var_1kg"].id, 64.0, sample_world["owner"].id)
    assert client.get("/shops/api/neighborhoods").get_json()["total_areas"] >= 2
    assert client.get("/products/api/brands").get_json()["count"] >= 1
    assert b"Shop A" in client.get("/shops/").data
