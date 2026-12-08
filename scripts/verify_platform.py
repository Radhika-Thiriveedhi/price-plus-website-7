"""Smoke verifier exercising Flask app routes, security headers, and RBAC."""
import os
import sys

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from app import create_app
from app.models import Category, Product, ProductVariant, Shop, User
from app.services.price_service import upsert_shop_price
from extensions import db


def run_smoke_verification() -> dict:
    app = create_app("testing")
    with app.app_context():
        db.create_all()
        admin = User(full_name="Smoke Admin", username="smoke_adm", email="adm@smoke.local", role="admin")
        admin.set_password("secret123")
        owner = User(full_name="Smoke Owner", username="smoke_own", email="own@smoke.local", role="shop_owner")
        owner.set_password("secret123")
        db.session.add_all([admin, owner])
        db.session.flush()

        cat = Category(name="Staples", slug="staples")
        shop = Shop(
            name="Smoke Kirana",
            slug="smoke-kirana",
            owner_id=owner.id,
            address_line="10 Main St",
            neighborhood="Indiranagar",
            city="Bengaluru",
            pincode="560038",
            phone="9999911111",
            verification_status="approved",
        )
        db.session.add_all([cat, shop])
        db.session.flush()

        prod = Product(name="Rice", brand="SmokeBrand", slug="smoke-rice", category_id=cat.id, created_by_id=owner.id)
        db.session.add(prod)
        db.session.flush()
        var = ProductVariant(
            product_id=prod.id,
            variant_name="1 kg Pack",
            quantity_value=1.0,
            unit="kg",
            normalized_base_qty=1.0,
            base_unit="kg",
            packaging_type="Pouch",
        )
        db.session.add(var)
        db.session.commit()
        upsert_shop_price(shop.id, var.id, 65.0, owner.id)

        client = app.test_client()
        for path in ("/", "/health", "/api/stats", "/products/", "/shops/", "/prices/", "/cheapest-shops", f"/compare/{var.id}/api"):
            res = client.get(path)
            assert res.status_code == 200, f"Unexpected {res.status_code} on {path}"
            assert res.headers.get("X-Content-Type-Options") == "nosniff"
        assert client.get("/media/product_images/../../config.py").status_code == 404
        assert client.get("/admin/users", follow_redirects=False).status_code == 302
        return {"status": "ok", "checked_routes": 8, "variant_id": var.id}


if __name__ == "__main__":
    report = run_smoke_verification()
    print(f"verify_platform PASS: {report}")
