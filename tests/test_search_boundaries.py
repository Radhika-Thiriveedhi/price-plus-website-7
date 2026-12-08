"""Boundary tests for search truncation, sorting, and shop directory queries."""
from app.services.product_service import search_products
from app.services.shop_service import list_shops
from app.utils.validators import sanitize_search_query


def test_search_query_truncation_and_whitespace_cleanup():
    raw = "   " + ("rice " * 40)
    cleaned = sanitize_search_query(raw)
    assert len(cleaned) <= 100
    assert not cleaned.startswith(" ") and not cleaned.endswith(" ")
