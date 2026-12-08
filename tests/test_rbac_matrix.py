"""Role-based access control matrix across PricePulse blueprints."""
from app.services.price_service import upsert_shop_price
from tests.conftest import login_as


def test_anonymous_redirects_on_protected_routes(client):
    for path in ("/dashboard/", "/watchlist/", "/profile/", "/prices/add", "/admin/users"):
        res = client.get(path, follow_redirects=False)
        assert res.status_code == 302
        assert "/login" in res.headers.get("Location", "")


def test_customer_cannot_access_owner_or_admin_endpoints(client, sample_world):
    login_as(client, "cust1@test.local")
    for path in (
        "/dashboard/shop-owner",
        "/dashboard/admin",
        "/prices/add",
        "/products/add",
        "/shops/add",
        "/admin/shops",
        "/admin/activity-logs",
    ):
        assert client.get(path).status_code == 403
