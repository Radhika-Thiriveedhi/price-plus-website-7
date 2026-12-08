"""JSON API contract tests across blueprints."""
from app.services.price_service import upsert_shop_price


def test_home_health_and_stats_api(client, sample_world):
    assert client.get("/health").get_json()["status"] == "ok"
    res = client.get("/api/stats")
    assert res.status_code == 200
    payload = res.get_json()
    assert payload["status"] == "ok"
    assert payload["metrics"]["total_shops"] >= 3


def test_products_list_json_api(client, sample_world):
    res = client.get("/products/api/list?q=Masoori")
    assert res.status_code == 200
    data = res.get_json()
    assert data["count"] == 1
    assert data["products"][0]["brand"] == "Royal Harvest"


def test_shops_and_inventory_json_api(client, sample_world):
    res = client.get("/shops/api/list")
    assert res.status_code == 200
    assert res.get_json()["count"] >= 3

    sa = sample_world["shop_a"]
    upsert_shop_price(sa.id, sample_world["var_1kg"].id, 66.0, sample_world["owner"].id)
    inv_res = client.get(f"/shops/{sa.id}/api/inventory")
    assert inv_res.status_code == 200
    assert inv_res.get_json()["count"] == 1


def test_prices_list_json_api(client, sample_world):
    upsert_shop_price(sample_world["shop_a"].id, sample_world["var_1kg"].id, 62.0, sample_world["owner"].id)
    res = client.get("/prices/api/list?freshness=recent")
    assert res.status_code == 200
    assert res.get_json()["count"] >= 1


def test_comparison_summary_json_api(client, sample_world):
    v = sample_world["var_1kg"]
    upsert_shop_price(sample_world["shop_a"].id, v.id, 65.0, sample_world["owner"].id)
    upsert_shop_price(sample_world["shop_b"].id, v.id, 60.0, sample_world["owner"].id)
    res = client.get(f"/compare/{v.id}/api")
    assert res.status_code == 200
    data = res.get_json()
    assert data["lowest_price"] == 60.0
    assert data["max_savings"] == 5.0
    assert client.get("/compare/999999/api").status_code == 404


def test_price_reports_json_api(client, sample_world):
    from app.services.verification_service import submit_price_report

    submit_price_report(
        sample_world["shop_a"].id,
        sample_world["var_1kg"].id,
        sample_world["cust1"].id,
        59.0,
    )
    res = client.get("/price-reports/api/list?status=pending")
    assert res.status_code == 200
    assert res.get_json()["count"] >= 1


def test_watchlist_json_api_authenticated(client, sample_world):
    from app.services.watchlist_service import add_or_update_watchlist
    from tests.conftest import login_as

    add_or_update_watchlist(sample_world["cust1"].id, sample_world["var_1kg"].id, target_price=65.0)
    login_as(client, "cust1@test.local")
    res = client.get("/watchlist/api/list")
    assert res.status_code == 200
    assert res.get_json()["count"] == 1


def test_admin_overview_api_enforces_rbac(client, sample_world):
    from tests.conftest import login_as

    login_as(client, "cust1@test.local")
    assert client.get("/admin/api/overview").status_code == 403

    login_as(client, "admin@test.local")
    res = client.get("/admin/api/overview")
    assert res.status_code == 200
    assert "metrics" in res.get_json()
