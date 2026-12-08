"""JSON API contract tests across blueprints."""
from app.services.price_service import upsert_shop_price


def test_home_health_and_stats_api(client, sample_world):
    assert client.get("/health").get_json()["status"] == "ok"
    res = client.get("/api/stats")
    assert res.status_code == 200
    payload = res.get_json()
    assert payload["status"] == "ok"
    assert payload["metrics"]["total_shops"] >= 3
