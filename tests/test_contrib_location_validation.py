"""Unit tests for shop phone and neighborhood normalization helpers."""
from app.utils.location_helpers import normalize_neighborhood, validate_shop_phone


def test_phone_and_neighborhood_normalization():
    assert validate_shop_phone("+91 98450 11220") is True
    assert validate_shop_phone("12345") is False
    assert normalize_neighborhood("  indiranagar   100ft   road ") == "Indiranagar 100Ft Road"
