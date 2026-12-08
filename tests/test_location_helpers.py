"""Unit tests for slugify, haversine distance, and area matching."""
from app.utils.location_helpers import (
    haversine_km,
    matches_area,
    slugify,
    sort_shops_by_distance,
    validate_coordinates,
)


def test_slugify_and_distance_sorting(sample_world):
    assert slugify("Royal Harvest – Rice (1kg)!") == "royal-harvest-rice-1kg"
    assert validate_coordinates(12.9716, 77.5946) is True
    assert validate_coordinates(99.0, 77.5) is False
    assert haversine_km(12.97, 77.59, 12.97, 77.59) == 0.0

    sa, sb = sample_world["shop_a"], sample_world["shop_b"]
    sa.latitude, sa.longitude = 12.9784, 77.6408
    sb.latitude, sb.longitude = 12.9250, 77.5938
    ranked = sort_shops_by_distance([sb, sa], 12.9780, 77.6400)
    assert ranked[0]["shop"].id == sa.id
    assert matches_area(sa, sa.neighborhood[:5]) is True
