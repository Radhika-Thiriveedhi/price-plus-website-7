"""Unit tests for report_service analytics aggregations."""
from app.services.price_service import upsert_shop_price
from app.services.report_service import (
    get_category_distribution,
    get_platform_overview_metrics,
    get_price_analysis_data,
    get_product_trends_data,
    get_shop_performance_data,
)


def test_price_analysis_and_shop_scorecard_calculations(sample_world):
    owner = sample_world["owner"]
    v = sample_world["var_1kg"]
    upsert_shop_price(sample_world["shop_a"].id, v.id, 60.0, owner.id)
    upsert_shop_price(sample_world["shop_b"].id, v.id, 75.0, owner.id)

    analysis = get_price_analysis_data()
    assert len(analysis) == 1
    assert analysis[0]["spread"] == 15.0
    assert analysis[0]["spread_pct"] == 20.0

    perf = get_shop_performance_data()
    winners = [row for row in perf if row["cheapest_wins"] >= 1]
    assert winners and winners[0]["freshness_score"] == 100
