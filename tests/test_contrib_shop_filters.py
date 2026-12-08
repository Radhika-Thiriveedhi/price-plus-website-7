"""Shop neighborhood counts and directory filter tests."""
from app.services.shop_service import get_shop_neighborhood_counts, list_shops


def test_shop_neighborhood_counts_and_type_filter(sample_world):
    counts = get_shop_neighborhood_counts()
    assert counts.get("Indiranagar") == 1
    assert counts.get("Jayanagar") == 1
    filtered = list_shops(shop_type=sample_world["shop_a"].shop_type)
    assert any(s.id == sample_world["shop_a"].id for s in filtered)


def test_shop_neighborhoods_json_endpoint(client, sample_world):
    res = client.get("/shops/api/neighborhoods")
    assert res.status_code == 200
    payload = res.get_json()
    assert payload["total_areas"] == 3
    assert payload["neighborhoods"]["Indiranagar"] == 1


def test_missing_shop_and_unauthorized_edit_responses(client, sample_world):
    from tests.conftest import login_as

    assert client.get("/shops/999999").status_code == 404
    login_as(client, "cust1@test.local")
    assert client.get(f"/shops/{sample_world['shop_a'].id}/edit").status_code == 403


def test_shop_api_inventory_filters_by_query(client, sample_world):
    from app.services.price_service import upsert_shop_price

    sa = sample_world["shop_a"]
    upsert_shop_price(sa.id, sample_world["var_1kg"].id, 65.0, sample_world["owner"].id)
    miss = client.get(f"/shops/{sa.id}/api/inventory?q=NonExistentItemXYZ")
    assert miss.status_code == 200
    assert miss.get_json()["count"] == 0
