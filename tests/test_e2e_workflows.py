"""End-to-end tests covering shopper and shopkeeper-admin verification workflows."""
from app.models.notification import Notification
from app.models.price_report import PriceReport
from app.models.shop import Shop
from app.services.price_service import upsert_shop_price
from tests.conftest import login_as


def test_e2e_shopper_discover_watch_and_alert_workflow(client, sample_world):
    v = sample_world["var_1kg"]
    upsert_shop_price(sample_world["shop_a"].id, v.id, 74.0, sample_world["owner"].id)

    # 1. New customer registers and discovers product via search
    reg = client.post(
        "/register",
        data={
            "full_name": "E2E Shopper",
            "username": "e2e_shopper",
            "email": "e2e@example.com",
            "neighborhood": "Koramangala",
            "city": "Bengaluru",
            "password": "password123",
            "confirm_password": "password123",
        },
        follow_redirects=True,
    )
    assert reg.status_code == 200
    assert b"Royal Harvest" in client.get("/products/search?q=Masoori").data

    # 2. Customer watches exact variant with target 70
    client.post(
        "/watchlist/add",
        data={"variant_id": v.id, "target_price": "70.00", "notify_on_drop": "on"},
        follow_redirects=True,
    )

    # 3. Owner drops price to 68 -> shopper gets alert and views comparison
    upsert_shop_price(sample_world["shop_a"].id, v.id, 68.0, sample_world["owner"].id)
    assert Notification.query.filter(Notification.notification_type == "price_drop").count() >= 1
    assert b"68.00" in client.get(f"/compare/{v.id}").data


def test_e2e_shopkeeper_onboarding_approval_and_report_review(client, sample_world):
    # 1. Shopkeeper self-onboards with pending store
    client.post(
        "/register/shop-owner",
        data={
            "full_name": "Deepa Stores",
            "username": "deepa_owner",
            "email": "deepa@example.com",
            "phone": "9845000111",
            "password": "password123",
            "confirm_password": "password123",
            "shop_name": "Deepa Provision Mart",
            "shop_type": "Kirana & Groceries",
            "address_line": "44 12th Main",
            "neighborhood": "Indiranagar",
            "city": "Bengaluru",
            "pincode": "560038",
            "opening_hours": "7 AM - 9 PM",
        },
        follow_redirects=True,
    )
    shop = Shop.query.filter_by(name="Deepa Provision Mart").first()
    assert shop is not None and shop.verification_status == "pending"

    # 2. Admin approves store
    login_as(client, "admin@test.local")
    client.post(f"/admin/shops/{shop.id}/status", data={"status": "approved"}, follow_redirects=True)

    # 3. Shop owner sets price and customer submits lower community price report
    login_as(client, "deepa@example.com")
    client.post(
        "/prices/add",
        data={"shop_id": shop.id, "variant_id": sample_world["var_1kg"].id, "current_price": 71.0, "currency": "INR", "in_stock": "y"},
        follow_redirects=True,
    )
    login_as(client, "cust1@test.local")
    client.post(
        "/price-reports/submit",
        data={"shop_id": shop.id, "variant_id": sample_world["var_1kg"].id, "reported_price": 66.5, "observed_date": "2026-12-08"},
        follow_redirects=True,
    )
    rep = PriceReport.query.filter_by(shop_id=shop.id).first()
    assert rep is not None and rep.status == "pending"

    # 4. Admin approves community report to publish verified price
    login_as(client, "admin@test.local")
    client.post(f"/admin/verification-queue/{rep.id}/decide", data={"decision": "approved", "apply_to_shop_price": "1"}, follow_redirects=True)
    assert b"Deepa Provision Mart" in client.get("/cheapest-shops").data
