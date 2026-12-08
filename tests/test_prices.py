from app.models.price_history import PriceHistory
from app.models.shop_product import ShopProduct
from tests.conftest import login_as


def test_owner_price_creation_and_update_logs_history(client, sample_world):
    login_as(client, "owner@test.local")
    shop_a = sample_world["shop_a"]
    var_1kg = sample_world["var_1kg"]

    res = client.post(
        "/prices/add",
        data={
            "shop_id": shop_a.id,
            "variant_id": var_1kg.id,
            "current_price": 65.0,
            "currency": "INR",
            "in_stock": "y",
            "notes": "Morning price",
        },
        follow_redirects=True,
    )
    assert res.status_code == 200
    sp = ShopProduct.query.filter_by(shop_id=shop_a.id, variant_id=var_1kg.id).first()
    assert sp is not None
    assert sp.current_price == 65.0

    # Update price to 62 and verify history captures delta
    client.post(
        f"/shop-products/{sp.id}/quick-price",
        data={"price": "62.00", "note": "Weekend drop"},
        follow_redirects=True,
    )
    histories = PriceHistory.query.filter_by(shop_id=shop_a.id, variant_id=var_1kg.id).all()
    assert len(histories) == 2
    assert histories[-1].price == 62.0
    assert histories[-1].price_change == -3.0



def test_verified_active_listings_filters_out_of_stock(sample_world):
    from app.services.price_service import get_verified_active_listings, upsert_shop_price

    owner = sample_world["owner"]
    var_1kg = sample_world["var_1kg"]
    upsert_shop_price(sample_world["shop_a"].id, var_1kg.id, 64.0, owner.id, in_stock=True)
    upsert_shop_price(sample_world["shop_b"].id, var_1kg.id, 61.0, owner.id, in_stock=False)
    active = get_verified_active_listings(var_1kg.id)
    assert len(active) == 1
    assert active[0].shop_id == sample_world["shop_a"].id
