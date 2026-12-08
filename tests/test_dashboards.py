"""Role-specific dashboard routing and workspace rendering tests."""
from app.services.price_service import upsert_shop_price
from tests.conftest import login_as


def test_dashboard_role_redirects(client, sample_world):
    login_as(client, "cust1@test.local")
    r1 = client.get("/dashboard/", follow_redirects=False)
    assert "/dashboard/customer" in r1.headers.get("Location", "")
    assert client.get("/dashboard/customer").status_code == 200

    login_as(client, "owner@test.local")
    r2 = client.get("/dashboard/", follow_redirects=False)
    assert "/dashboard/shop-owner" in r2.headers.get("Location", "")

    login_as(client, "admin@test.local")
    r3 = client.get("/dashboard/", follow_redirects=False)
    assert "/dashboard/admin" in r3.headers.get("Location", "")
