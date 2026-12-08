import pytest
from app import create_app
from extensions import db
from app.models.category import Category
from app.models.customer_profile import CustomerProfile
from app.models.product import Product
from app.models.product_variant import ProductVariant
from app.models.shop import Shop
from app.models.shop_member import ShopMember
from app.models.user import User


@pytest.fixture
def app():
    flask_app = create_app("testing")
    with flask_app.app_context():
        db.create_all()
        yield flask_app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def sample_world(app):
    """Create deterministic users, shops, category, product, and variants for tests."""
    admin = User(full_name="Admin User", username="admin", email="admin@test.local", role="admin")
    admin.set_password("secret123")

    owner = User(full_name="Shop Owner", username="owner1", email="owner@test.local", role="shop_owner")
    owner.set_password("secret123")

    cust1 = User(full_name="Customer One", username="cust1", email="cust1@test.local", role="customer")
    cust1.set_password("secret123")

    cust2 = User(full_name="Customer Two", username="cust2", email="cust2@test.local", role="customer")
    cust2.set_password("secret123")

    db.session.add_all([admin, owner, cust1, cust2])
    db.session.flush()

    for u in (admin, owner, cust1, cust2):
        db.session.add(CustomerProfile(user_id=u.id, neighborhood="Indiranagar", city="Bengaluru"))

    shop_a = Shop(
        name="Shop A Provisions",
        slug="shop-a-provisions",
        owner_id=owner.id,
        shop_type="Kirana & Groceries",
        address_line="10 Main St",
        neighborhood="Indiranagar",
        city="Bengaluru",
        pincode="560038",
        phone="9999900001",
        verification_status="approved",
        is_active=True,
    )
    shop_b = Shop(
        name="Shop B Mart",
        slug="shop-b-mart",
        owner_id=owner.id,
        shop_type="Supermarket",
        address_line="20 Cross Rd",
        neighborhood="Jayanagar",
        city="Bengaluru",
        pincode="560011",
        phone="9999900002",
        verification_status="approved",
        is_active=True,
    )
    shop_c = Shop(
        name="Shop C Corner",
        slug="shop-c-corner",
        owner_id=owner.id,
        shop_type="Mini-Mart",
        address_line="30 Park Ave",
        neighborhood="Koramangala",
        city="Bengaluru",
        pincode="560095",
        phone="9999900003",
        verification_status="approved",
        is_active=True,
    )
    db.session.add_all([shop_a, shop_b, shop_c])
    db.session.flush()

    for s in (shop_a, shop_b, shop_c):
        db.session.add(ShopMember(shop_id=s.id, user_id=owner.id, member_role="owner"))

    cat = Category(name="Groceries", slug="groceries", icon_name="basket")
    db.session.add(cat)
    db.session.flush()

    prod = Product(
        name="Sona Masoori Rice",
        brand="Royal Harvest",
        slug="royal-harvest-sona-masoori-rice",
        category_id=cat.id,
        created_by_id=admin.id,
    )
    db.session.add(prod)
    db.session.flush()

    var_1kg = ProductVariant(
        product_id=prod.id,
        variant_name="1 kg Pouch",
        quantity_value=1.0,
        unit="kg",
        packaging_type="Pouch",
        mrp=75.0,
    )
    var_1kg.sync_normalized_quantity()

    var_500g = ProductVariant(
        product_id=prod.id,
        variant_name="500 g Pouch",
        quantity_value=500.0,
        unit="g",
        packaging_type="Pouch",
        mrp=42.0,
    )
    var_500g.sync_normalized_quantity()

    db.session.add_all([var_1kg, var_500g])
    db.session.commit()

    return {
        "admin": admin,
        "owner": owner,
        "cust1": cust1,
        "cust2": cust2,
        "shop_a": shop_a,
        "shop_b": shop_b,
        "shop_c": shop_c,
        "category": cat,
        "product": prod,
        "var_1kg": var_1kg,
        "var_500g": var_500g,
    }


def login_as(client, email: str, password: str = "secret123"):
    client.get("/logout", follow_redirects=False)
    return client.post(
        "/login",
        data={"identifier": email, "password": password},
        follow_redirects=True,
    )
