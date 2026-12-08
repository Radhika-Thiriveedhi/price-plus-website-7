"""Verify __repr__ diagnostics across ORM models."""
from app.models import Category, Product, Shop
from app.services.price_service import upsert_shop_price


def test_model_repr_strings(sample_world):
    assert "<Category" in repr(sample_world["category"])
    assert "<Product" in repr(sample_world["product"])
    assert "<Shop" in repr(sample_world["shop_a"])
    sp = upsert_shop_price(sample_world["shop_a"].id, sample_world["var_1kg"].id, 65.0, sample_world["owner"].id)
    assert "<ShopProduct" in repr(sp)
