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
