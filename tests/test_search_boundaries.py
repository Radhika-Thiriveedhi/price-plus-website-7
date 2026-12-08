"""Boundary tests for search truncation, sorting, and shop directory queries."""
from app.services.product_service import search_products
from app.services.shop_service import list_shops
from app.utils.validators import sanitize_search_query


def test_search_query_truncation_and_whitespace_cleanup():
    raw = "   " + ("rice " * 40)
    cleaned = sanitize_search_query(raw)
    assert len(cleaned) <= 100
    assert not cleaned.startswith(" ") and not cleaned.endswith(" ")


def test_product_sort_variants_and_shop_neighborhood_filter(sample_world):
    assert len(search_products(query="Masoori", sort="brand")) == 1
    assert len(search_products(query="Masoori", sort="newest")) == 1
    assert len(search_products(category_id=sample_world["category"].id, brand="Royal Harvest")) == 1
    assert len(list_shops(neighborhood=sample_world["shop_a"].neighborhood)) == 1
