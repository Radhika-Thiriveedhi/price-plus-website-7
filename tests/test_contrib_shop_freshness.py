"""Shop inventory freshness bucket summary tests."""
from datetime import timedelta

from app.services.price_service import summarize_shop_freshness, upsert_shop_price
from app.utils.date_helpers import utcnow


def test_summarize_shop_freshness_buckets(sample_world):
    now = utcnow()
    sa = sample_world["shop_a"]
    upsert_shop_price(sa.id, sample_world["var_1kg"].id, 65.0, sample_world["owner"].id, last_updated_at=now)
    upsert_shop_price(sa.id, sample_world["var_500g"].id, 35.0, sample_world["owner"].id, last_updated_at=now - timedelta(days=9))
    summary = summarize_shop_freshness(sa.id)
    assert summary["recent"] == 1
    assert summary["stale"] == 1
    assert summary["total"] == 2


def test_prices_api_freshness_tier_filters(client, sample_world):
    now = utcnow()
    upsert_shop_price(sample_world["shop_a"].id, sample_world["var_1kg"].id, 65.0, sample_world["owner"].id, last_updated_at=now)
    upsert_shop_price(sample_world["shop_b"].id, sample_world["var_500g"].id, 34.0, sample_world["owner"].id, last_updated_at=now - timedelta(days=10))

    recent_res = client.get("/prices/api/list?freshness=recent")
    stale_res = client.get("/prices/api/list?freshness=stale")
    assert recent_res.get_json()["count"] == 1
    assert stale_res.get_json()["count"] == 1


def test_prices_directory_html_filter_by_shop(client, sample_world):
    sa = sample_world["shop_a"]
    upsert_shop_price(sa.id, sample_world["var_1kg"].id, 67.0, sample_world["owner"].id)
    res = client.get(f"/prices/?shop_id={sa.id}")
    assert res.status_code == 200
    assert b"Shop A" in res.data
