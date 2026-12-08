"""Unit tests for shop directory summary aggregator."""
from app.services.shop_service import get_shop_directory_summary


def test_shop_directory_summary_counts_approved_and_areas(sample_world):
    summary = get_shop_directory_summary()
    assert summary["approved_count"] == 3
    assert len(summary["neighborhoods"]) >= 2
