"""Tests for spatial shop proximity filtering."""
from app.services.shop_service import find_shops_near_point
from extensions import db


def test_find_shops_near_point_radius_filter(sample_world):
    sa, sb = sample_world["shop_a"], sample_world["shop_b"]
    sa.latitude, sa.longitude = 12.9784, 77.6408
    sb.latitude, sb.longitude = 12.9100, 77.5200
    db.session.commit()

    nearby = find_shops_near_point(12.9780, 77.6400, max_km=3.0)
    assert len(nearby) == 1
    assert nearby[0]["shop"].id == sa.id
