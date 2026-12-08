"""Unit tests for archiving shop price listings."""
from app.services.price_service import archive_shop_listing, upsert_shop_price


def test_archive_shop_listing_lifecycle(sample_world):
    listing = upsert_shop_price(sample_world["shop_a"].id, sample_world["var_1kg"].id, 65.0, sample_world["owner"].id)
    assert archive_shop_listing(listing.id, sample_world["owner"].id) is True
    assert archive_shop_listing(listing.id, sample_world["owner"].id) is False
