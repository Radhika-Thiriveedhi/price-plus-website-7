"""Tests for user notifications and customer profile preferences."""
from app.models.notification import Notification
from app.services.notification_service import create_notification
from extensions import db
from tests.conftest import login_as


def test_notifications_mark_read_and_read_all(client, sample_world):
    cust1 = sample_world["cust1"]
    n1 = create_notification(cust1.id, "Alert One", "Body 1", link_url="/products/")
    n2 = create_notification(cust1.id, "Alert Two", "Body 2")
    db.session.commit()

    login_as(client, "cust1@test.local")
    assert client.get("/notifications/").status_code == 200

    res1 = client.post(f"/notifications/{n1.id}/read", follow_redirects=False)
    assert res1.status_code == 302
    assert db.session.get(Notification, n1.id).is_read is True

    res_all = client.post("/notifications/read-all", follow_redirects=True)
    assert res_all.status_code == 200
    assert db.session.get(Notification, n2.id).is_read is True


def test_profile_view_and_preference_updates(client, sample_world):
    login_as(client, "cust2@test.local")
    assert client.get("/profile/").status_code == 200

    res = client.post(
        "/profile/edit",
        data={
            "full_name": "Customer Two Updated",
            "email": "cust2@example.com",
            "phone": "9000011223",
            "neighborhood": "Jayanagar 4th Block",
            "city": "Bengaluru",
            "pincode": "560011",
            "preferred_radius_km": 6.5,
            "preferred_currency": "INR",
            "bio": "Organic pantry shopper",
            "notify_price_drops": "y",
            "notify_report_updates": "y",
        },
        follow_redirects=True,
    )
    assert res.status_code == 200
    assert b"Customer Two Updated" in res.data
    assert b"Jayanagar 4th Block" in res.data
