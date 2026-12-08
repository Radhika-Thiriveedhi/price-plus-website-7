"""Tests for category catalog routes, admin categories, and CSV exports."""
from app.models.category import Category
from app.services.price_service import upsert_shop_price
from tests.conftest import login_as


def test_category_browsing_and_admin_category_management(client, sample_world):
    cat = sample_world["category"]
    assert client.get("/categories/").status_code == 200
    assert client.get(f"/categories/{cat.slug}").status_code == 200

    login_as(client, "admin@test.local")
    create_res = client.post(
        "/admin/categories",
        data={
            "name": "Dairy & Bakery",
            "description": "Milk, curd, and bread",
            "icon_name": "cup",
            "display_order": 2,
            "is_active": "y",
        },
        follow_redirects=True,
    )
    assert create_res.status_code == 200
    created = Category.query.filter_by(name="Dairy & Bakery").first()
    assert created is not None

    # Toggle category inactive & verify slug lookup returns 404
    client.post(f"/admin/categories/{created.id}/toggle", follow_redirects=True)
    assert client.get(f"/categories/{created.slug}").status_code == 404


def test_shop_performance_csv_download(client, sample_world):
    upsert_shop_price(sample_world["shop_a"].id, sample_world["var_1kg"].id, 65.0, sample_world["owner"].id)
    res = client.get("/reports/shop-performance/export")
    assert res.status_code == 200
    assert b"Freshness Score %" in res.data
    assert b"Shop A" in res.data
