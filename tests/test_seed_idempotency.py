"""Tests verifying demo seed script populates once and stays idempotent."""
from app.models.product import Product
from app.models.shop import Shop
from app.models.user import User
from app.seed import seed_demo_data


def test_seed_demo_data_populates_and_is_idempotent(app):
    with app.app_context():
        assert User.query.count() == 0
        seed_demo_data()
        u_count = User.query.count()
        s_count = Shop.query.count()
        p_count = Product.query.count()
        assert u_count >= 5 and s_count >= 4 and p_count >= 6

        seed_demo_data()
        assert User.query.count() == u_count
        assert Shop.query.count() == s_count
        assert Product.query.count() == p_count


def test_seeded_demo_admin_login_credentials(app):
    with app.app_context():
        seed_demo_data()
        admin = User.query.filter_by(email="admin@pricepulse.local").first()
        assert admin is not None and admin.is_admin
        assert admin.check_password("admin123") is True
