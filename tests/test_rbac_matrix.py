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


def test_shop_owner_isolated_from_other_owners_shop_and_admin(client, sample_world):
    from app.models.shop import Shop
    from app.models.user import User
    from extensions import db

    other = User(full_name="Other Owner", username="other_own", email="other@test.local", role="shop_owner", phone="9999900001")
    other.set_password("secret123")
    db.session.add(other)
    db.session.flush()
    other_shop = Shop(
        name="Other Shop",
        slug="other-shop",
        owner_id=other.id,
        address_line="1 Cross",
        neighborhood="Malleshwaram",
        city="Bengaluru",
        pincode="560003",
        phone="9999900001",
        verification_status="pending",
    )
    db.session.add(other_shop)
    db.session.commit()

    listing = upsert_shop_price(sample_world["shop_a"].id, sample_world["var_1kg"].id, 70.0, sample_world["owner"].id)
    login_as(client, "other@test.local")
    assert client.get(f"/shops/{sample_world['shop_a'].id}/edit").status_code == 403
    assert client.post(f"/shop-products/{listing.id}/toggle-stock").status_code == 403
    assert client.post(f"/shop-products/{listing.id}/quick-price", data={"price": "50.0"}).status_code == 403
    assert client.get("/admin/users").status_code == 403
