"""Tests for slug-based product service helpers."""
from app.services.product_service import get_product_by_slug


def test_get_product_by_slug(sample_world):
    prod = sample_world["product"]
    found = get_product_by_slug(prod.slug)
    assert found is not None and found.id == prod.id
    assert get_product_by_slug("missing-slug-xyz") is None
