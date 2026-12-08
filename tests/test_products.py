from app.models.product import Product
from tests.conftest import login_as


def test_product_listing_and_search(client, sample_world):
    res = client.get("/products/")
    assert res.status_code == 200
    assert b"Sona Masoori Rice" in res.data

    search = client.get("/products/search?q=Masoori")
    assert search.status_code == 200
    assert b"Royal Harvest" in search.data


def test_shop_owner_can_add_product_and_variant(client, sample_world):
    login_as(client, "owner@test.local")
    res = client.post(
        "/products/add",
        data={
            "name": "Sunflower Oil",
            "brand": "Fortune",
            "category_id": sample_world["category"].id,
            "sku_code": "OIL-1L",
            "description": "Refined cooking oil",
            "variant_name": "1 L Pouch",
            "quantity_value": 1.0,
            "unit": "l",
            "packaging_type": "Pouch",
            "mrp": 155.0,
        },
        follow_redirects=True,
    )
    assert res.status_code == 200
    prod = Product.query.filter_by(name="Sunflower Oil").first()
    assert prod is not None
    assert len(prod.variants) == 1
    assert prod.variants[0].base_unit == "L"
    assert prod.variants[0].normalized_base_qty == 1.0
