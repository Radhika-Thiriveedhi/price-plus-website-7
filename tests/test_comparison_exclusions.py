"""Tests verifying listing exclusion rules in variant price comparison."""
from app.models.shop_product import ShopProduct
from app.services.comparison_service import get_variant_comparison
from app.services.price_service import upsert_shop_price
from extensions import db


def test_excluded_listings_include_pending_rejected_inactive_and_stock(sample_world):
    owner = sample_world["owner"]
    v = sample_world["var_1kg"]
    upsert_shop_price(sample_world["shop_a"].id, v.id, 65.0, owner.id, verification_status="pending")
    upsert_shop_price(sample_world["shop_b"].id, v.id, 62.0, owner.id, verification_status="rejected")
    upsert_shop_price(sample_world["shop_c"].id, v.id, 59.0, owner.id, in_stock=False)

    comp = get_variant_comparison(v.id)
    assert len(comp["eligible_rows"]) == 0
    assert len(comp["excluded_rows"]) == 3
    reasons = " ".join(r["exclusion_reason"] for r in comp["excluded_rows"])
    assert "Pending" in reasons and "Rejected" in reasons and "Out of stock" in reasons


def test_inactive_shop_or_listing_handling(sample_world):
    owner = sample_world["owner"]
    v = sample_world["var_1kg"]
    sp = upsert_shop_price(sample_world["shop_a"].id, v.id, 64.0, owner.id)
    sp.is_active = False
    db.session.commit()
    comp = get_variant_comparison(v.id)
    assert len(comp["eligible_rows"]) == 0
    assert "Inactive" in comp["excluded_rows"][0]["exclusion_reason"]
