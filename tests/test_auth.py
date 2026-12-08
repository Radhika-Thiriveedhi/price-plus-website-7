from app.models.shop import Shop
from app.models.user import User
from tests.conftest import login_as


def test_customer_registration_and_login(client):
    res = client.post(
        "/register",
        data={
            "full_name": "Kiran Rao",
            "username": "kiran_rao",
            "email": "kiran@example.com",
            "phone": "9880011223",
            "neighborhood": "Indiranagar",
            "city": "Bengaluru",
            "password": "password123",
            "confirm_password": "password123",
        },
        follow_redirects=True,
    )
    assert res.status_code == 200
    user = User.query.filter_by(email="kiran@example.com").first()
    assert user is not None
    assert user.role == "customer"

    client.post("/logout", follow_redirects=True)
    login_res = login_as(client, "kiran@example.com", "password123")
    assert b"Kiran Rao" in login_res.data


def test_shop_owner_registration_creates_pending_shop(client):
    res = client.post(
        "/register/shop-owner",
        data={
            "full_name": "Ramesh Shetty",
            "username": "ramesh_store",
            "email": "ramesh@example.com",
            "phone": "9880099887",
            "password": "password123",
            "confirm_password": "password123",
            "shop_name": "Shetty Kirana",
            "shop_type": "Kirana & Groceries",
            "address_line": "12 Market Road",
            "neighborhood": "BTM Layout",
            "city": "Bengaluru",
            "pincode": "560076",
            "opening_hours": "7:00 AM - 9:00 PM",
        },
        follow_redirects=True,
    )
    assert res.status_code == 200
    shop = Shop.query.filter_by(name="Shetty Kirana").first()
    assert shop is not None
    assert shop.verification_status == "pending"


def test_role_based_access_control(client, sample_world):
    login_as(client, "cust1@test.local")
    res = client.get("/admin/verification-queue")
    assert res.status_code == 403

    res2 = client.get("/dashboard/shop-owner")
    assert res2.status_code == 403



def test_duplicate_registration_and_inactive_user_blocked(client, sample_world):
    from extensions import db

    cust1 = sample_world["cust1"]
    cust1.email = "cust1@example.com"
    db.session.commit()

    dup_res = client.post(
        "/register",
        data={
            "full_name": "Duplicate Customer",
            "username": "cust1_dupe",
            "email": "cust1@example.com",
            "password": "password123",
            "confirm_password": "password123",
        },
        follow_redirects=True,
    )
    assert b"already exists" in dup_res.data

    cust1.is_active = False
    db.session.commit()
    res = login_as(client, "cust1@example.com")
    assert b"deactivated" in res.data



def test_forgot_password_and_open_redirect_guard(client, sample_world):
    from extensions import db

    cust2 = sample_world["cust2"]
    cust2.email = "cust2@example.com"
    db.session.commit()

    reset_res = client.post(
        "/forgot-password",
        data={
            "email": "cust2@example.com",
            "new_password": "newsecret99",
            "confirm_password": "newsecret99",
        },
        follow_redirects=True,
    )
    assert reset_res.status_code == 200
    assert b"Password updated" in reset_res.data

    login_res = client.post(
        "/login?next=https://evil.example.com/phish",
        data={"identifier": "cust2@example.com", "password": "newsecret99"},
        follow_redirects=False,
    )
    assert login_res.status_code == 302
    assert "evil.example.com" not in login_res.headers.get("Location", "")
