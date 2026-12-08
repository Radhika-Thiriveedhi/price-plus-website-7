"""Tests for top category ranking and brand helpers."""
from app.services.product_service import get_top_active_categories


def test_get_top_active_categories(sample_world):
    top = get_top_active_categories(limit=4)
    assert len(top) >= 1 and top[0].id == sample_world["category"].id
