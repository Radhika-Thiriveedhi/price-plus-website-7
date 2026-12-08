from app.services.price_service import upsert_shop_price


def test_analytics_reports_routes(client, sample_world):
    owner = sample_world["owner"]
    var_1kg = sample_world["var_1kg"]
    upsert_shop_price(sample_world["shop_a"].id, var_1kg.id, 65.0, owner.id)
    upsert_shop_price(sample_world["shop_b"].id, var_1kg.id, 60.0, owner.id)

    for path in (
        "/reports/",
        "/reports/price-analysis",
        "/reports/shop-performance",
        "/reports/product-trends",
        "/cheapest-shops",
    ):
        res = client.get(path)
        assert res.status_code == 200
