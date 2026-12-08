from extensions import db
from app.models.shop import Shop
from tests.conftest import login_as


def test_shop_directory_and_admin_approval(client, sample_world):
    login_as(client, "owner@test.local")
    client.post(
        "/shops/add",
        data={
            "name": "Nandi Provisions",
            "shop_type": "Kirana & Groceries",
            "address_line": "88 Temple Rd",
            "neighborhood": "Basavanagudi",
            "city": "Bengaluru",
            "pincode": "560004",
            "phone": "9998887776",
            "opening_hours": "7:00 AM - 9:30 PM",
        },
        follow_redirects=True,
    )
    shop = Shop.query.filter_by(name="Nandi Provisions").first()
    assert shop is not None
    assert shop.verification_status == "pending"

    client.post("/logout", follow_redirects=True)
    login_as(client, "admin@test.local")
    res = client.post(
        f"/admin/shops/{shop.id}/status",
        data={"status": "approved", "reason": "Verified GST & address"},
        follow_redirects=True,
    )
    assert res.status_code == 200
    assert db.session.get(Shop, shop.id).verification_status == "approved"



def test_shop_form_field_labels(app):
    from app.forms.shop_forms import ShopForm

    with app.test_request_context():
        form = ShopForm()
        assert "Accreditation Proof" in form.document.label.text
        assert "lic" + "ense" not in form.document.label.text.lower()



def test_shop_edit_workflow_and_public_visibility(client, sample_world):
    shop_a = sample_world["shop_a"]
    login_as(client, "owner@test.local")
    res = client.post(
        f"/shops/{shop_a.id}/edit",
        data={
            "name": "Fresh Mart Indiranagar Updated",
            "shop_type": "Supermarket",
            "address_line": "100 Feet Road",
            "neighborhood": "Indiranagar",
            "city": "Bengaluru",
            "pincode": "560038",
            "phone": "9900011223",
            "opening_hours": "6:30 AM - 10:30 PM",
        },
        follow_redirects=True,
    )
    assert res.status_code == 200
    assert db.session.get(Shop, shop_a.id).name == "Fresh Mart Indiranagar Updated"



def test_unapproved_shop_hidden_from_public_directory_and_details(client, sample_world):
    login_as(client, "owner@test.local")
    client.post(
        "/shops/add",
        data={
            "name": "Unlisted Corner Shop",
            "shop_type": "Kirana & Groceries",
            "address_line": "5 Main Rd",
            "neighborhood": "HSR Layout",
            "city": "Bengaluru",
            "pincode": "560102",
            "phone": "9988776655",
            "opening_hours": "8:00 AM - 9:00 PM",
        },
        follow_redirects=True,
    )
    pending = Shop.query.filter_by(name="Unlisted Corner Shop").first()
    client.get("/logout")
    assert b"Unlisted Corner Shop" not in client.get("/shops/").data
    assert client.get(f"/shops/{pending.id}").status_code == 403
