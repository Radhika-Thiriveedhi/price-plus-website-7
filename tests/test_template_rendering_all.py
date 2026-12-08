"""Smoke rendering tests covering public and authenticated HTML templates."""
from app.services.price_service import upsert_shop_price
from tests.conftest import login_as


def test_public_html_views_render_200(client, sample_world):
    v = sample_world["var_1kg"]
    upsert_shop_price(sample_world["shop_a"].id, v.id, 65.0, sample_world["owner"].id)
    for url in (
        "/",
        "/about",
        "/contact",
        "/login",
        "/register",
        "/register/shop-owner",
        "/forgot-password",
        "/products/",
        f"/products/{sample_world['product'].id}",
        "/shops/",
        f"/shops/{sample_world['shop_a'].id}/products",
        "/prices/",
        "/price-reports/",
        "/cheapest-shops",
        f"/compare/{v.id}",
        f"/price-history/{v.id}",
        f"/price-history/{v.id}/trend",
    ):
        assert client.get(url).status_code == 200, f"Public GET failed: {url}"
