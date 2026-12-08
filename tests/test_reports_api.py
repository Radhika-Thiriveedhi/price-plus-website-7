"""API tests for /reports/api/summary analytics endpoint."""
from app.services.price_service import upsert_shop_price


def test_reports_summary_json_api(client, sample_world):
    upsert_shop_price(sample_world["shop_a"].id, sample_world["var_1kg"].id, 70.0, sample_world["owner"].id)
    upsert_shop_price(sample_world["shop_b"].id, sample_world["var_1kg"].id, 63.0, sample_world["owner"].id)
    res = client.get("/reports/api/summary")
    assert res.status_code == 200
    data = res.get_json()
    assert data["metrics"]["total_shops"] == 3
    assert data["top_spreads"][0]["spread"] == 7.0
