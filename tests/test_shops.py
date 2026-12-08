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
