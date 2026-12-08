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


def test_shop_owner_and_admin_dashboard_metrics(client, sample_world):
    upsert_shop_price(sample_world["shop_a"].id, sample_world["var_1kg"].id, 63.0, sample_world["owner"].id)
    login_as(client, "owner@test.local")
    owner_page = client.get("/dashboard/shop-owner")
    assert owner_page.status_code == 200
    assert b"Shop A" in owner_page.data

    login_as(client, "admin@test.local")
    admin_page = client.get("/dashboard/admin")
    assert admin_page.status_code == 200
    assert b"Platform Moderation Desk" in admin_page.data
    assert b"Approved Shops" in admin_page.data
