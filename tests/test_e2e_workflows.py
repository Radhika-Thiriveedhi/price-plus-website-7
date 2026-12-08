"""End-to-end user workflow tests spanning registration, watchlists, and alerts."""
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
            "neighborhood": "Indiranagar",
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
