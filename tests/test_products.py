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



def test_add_second_variant_and_edit_product(client, sample_world):
    prod = sample_world["product"]
    login_as(client, "owner@test.local")

    add_v = client.post(
        f"/products/{prod.id}/variants/add",
        data={
            "variant_name": "2 kg Bag",
            "quantity_value": 2.0,
            "unit": "kg",
            "packaging_type": "Bag",
            "barcode": "8901234567890",
            "mrp": 150.0,
        },
        follow_redirects=True,
    )
    assert add_v.status_code == 200
    assert any(v.variant_name == "2 kg Bag" for v in prod.variants)

    edit_p = client.post(
        f"/products/{prod.id}/edit",
        data={
            "name": "Sona Masoori Steam Rice",
            "brand": "Royal Harvest",
            "category_id": sample_world["category"].id,
            "sku_code": "RICE-SM-01",
            "description": "Aged everyday staple rice",
        },
        follow_redirects=True,
    )
    assert edit_p.status_code == 200
    assert b"Sona Masoori Steam Rice" in edit_p.data



def test_ml_to_litre_variant_normalization(sample_world):
    from app.services.product_service import add_variant_to_product

    variant = add_variant_to_product(
        sample_world["product"],
        {
            "variant_name": "250 ml Bottle",
            "quantity_value": 250.0,
            "unit": "ml",
            "packaging_type": "Bottle",
            "mrp": 30.0,
        },
        user_id=sample_world["owner"].id,
    )
    assert variant.base_unit == "L"
    assert variant.normalized_base_qty == 0.25
