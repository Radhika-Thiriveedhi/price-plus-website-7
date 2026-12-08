"""Extended tests for validator helpers."""
import pytest

from app.utils.validators import (
    allowed_file,
    normalize_sku,
    sanitize_search_query,
    validate_pincode,
    validate_positive_price,
)


def test_pincode_sku_and_search_validators():
    assert validate_pincode("560038") is True
    assert validate_pincode("12") is False
    assert normalize_sku(" rice-1kg! ") == "RICE-1KG"
    assert normalize_sku("   ") is None
    assert sanitize_search_query("  sona   masoori  ") == "sona masoori"
    assert allowed_file("bill.png", {"png", "jpg"}) is True
    assert allowed_file("payload.exe", {"png", "jpg"}) is False
    with pytest.raises(ValueError):
        validate_positive_price(-5)
