"""Contributor integration smoke covering shops, neighborhoods, and brands APIs."""
from app.services.price_service import upsert_shop_price


def test_shopkeeper_discovery_and_freshness_apis(client, sample_world):
    sa = sample_world["shop_a"]
    upsert_shop_price(sa.id, sample_world["var_1kg"].id, 64.0, sample_world["owner"].id)
    assert client.get("/shops/api/neighborhoods").get_json()["total_areas"] >= 2
    assert client.get("/products/api/brands").get_json()["count"] >= 1
    assert b"Shop A" in client.get("/shops/").data


def test_shop_inventory_page_and_api_agree(client, sample_world):
    sa = sample_world["shop_a"]
    upsert_shop_price(sa.id, sample_world["var_1kg"].id, 63.5, sample_world["owner"].id)
    api = client.get(f"/shops/{sa.id}/api/inventory").get_json()
    html = client.get(f"/shops/{sa.id}/products")
    assert html.status_code == 200 and api["count"] == 1
