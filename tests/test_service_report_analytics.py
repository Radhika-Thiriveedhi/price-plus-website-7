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


def test_overview_metrics_category_distribution_and_trends(sample_world):
    upsert_shop_price(sample_world["shop_a"].id, sample_world["var_1kg"].id, 65.0, sample_world["owner"].id)
    upsert_shop_price(sample_world["shop_a"].id, sample_world["var_1kg"].id, 61.0, sample_world["owner"].id)
    overview = get_platform_overview_metrics()
    assert overview["total_shops"] == 3 and overview["total_history"] == 2
    cats = get_category_distribution()
    assert cats and cats[0]["product_count"] >= 1
    trends = get_product_trends_data()
    assert trends and trends[0]["latest_direction"] == "down"
