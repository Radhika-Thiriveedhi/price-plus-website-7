from datetime import timedelta

from app.services.comparison_service import get_variant_comparison
from app.services.price_service import upsert_shop_price
from app.services.verification_service import submit_price_report
from app.utils.date_helpers import get_price_freshness, utcnow


def test_equivalent_variants_never_mixed(sample_world):
    owner = sample_world["owner"]
    shop_a = sample_world["shop_a"]
    shop_b = sample_world["shop_b"]
    var_1kg = sample_world["var_1kg"]
    var_500g = sample_world["var_500g"]

    upsert_shop_price(shop_a.id, var_1kg.id, 65.0, owner.id)
    upsert_shop_price(shop_b.id, var_500g.id, 35.0, owner.id)

    comp_1kg = get_variant_comparison(var_1kg.id)
    assert len(comp_1kg["eligible_rows"]) == 1
    assert comp_1kg["lowest_row"]["price"] == 65.0
    assert comp_1kg["lowest_row"]["shop"].id == shop_a.id


def test_freshness_tiers_and_stale_exclusion_rule(sample_world):
    now = utcnow()
    assert get_price_freshness(now, now)["status"] == "Recent"
    assert get_price_freshness(now - timedelta(days=2), now)["status"] == "Recent"
    assert get_price_freshness(now - timedelta(days=5), now)["status"] == "Needs confirmation"
    stale_info = get_price_freshness(now - timedelta(days=10), now)
    assert stale_info["status"] == "Stale"
    assert stale_info["is_stale"] is True

    owner = sample_world["owner"]
    var_1kg = sample_world["var_1kg"]
    # Shop A: 65 today, Shop B: 60 yesterday, Shop C: 50 but 12 days stale!
    upsert_shop_price(sample_world["shop_a"].id, var_1kg.id, 65.0, owner.id, last_updated_at=now)
    upsert_shop_price(
        sample_world["shop_b"].id,
        var_1kg.id,
        60.0,
        owner.id,
        last_updated_at=now - timedelta(days=1),
    )
    upsert_shop_price(
        sample_world["shop_c"].id,
        var_1kg.id,
        50.0,
        owner.id,
        last_updated_at=now - timedelta(days=12),
    )

    comp = get_variant_comparison(var_1kg.id)
    # Cheapest must be Shop B (60), excluding stale Shop C (50)
    assert comp["lowest_row"]["shop"].id == sample_world["shop_b"].id
    assert comp["lowest_row"]["price"] == 60.0
    assert len(comp["eligible_rows"]) == 2
    assert len(comp["excluded_rows"]) == 1
    assert comp["excluded_rows"][0]["shop"].id == sample_world["shop_c"].id


def test_community_report_does_not_overwrite_verified_price(client, sample_world):
    owner = sample_world["owner"]
    cust1 = sample_world["cust1"]
    shop_a = sample_world["shop_a"]
    var_1kg = sample_world["var_1kg"]

    upsert_shop_price(shop_a.id, var_1kg.id, 65.0, owner.id)
    submit_price_report(shop_a.id, var_1kg.id, cust1.id, 55.0, notes="Unverified shelf sighting")

    comp = get_variant_comparison(var_1kg.id)
    assert comp["lowest_row"]["price"] == 65.0
    assert len(comp["community_reports"]) == 1
    assert comp["community_reports"][0]["report"].reported_price == 55.0



def test_comparison_sort_modes_and_area_filter(client, sample_world):
    owner = sample_world["owner"]
    v = sample_world["var_1kg"]
    upsert_shop_price(sample_world["shop_a"].id, v.id, 66.0, owner.id)
    upsert_shop_price(sample_world["shop_b"].id, v.id, 61.0, owner.id)
    upsert_shop_price(sample_world["shop_c"].id, v.id, 72.0, owner.id)

    desc = get_variant_comparison(v.id, sort_by="price_desc")
    assert desc["eligible_rows"][0]["price"] == 72.0
    assert desc["eligible_rows"][-1]["price"] == 61.0
    assert desc["max_savings"] == 11.0

    filtered = get_variant_comparison(v.id, area_filter=sample_world["shop_a"].neighborhood)
    assert len(filtered["eligible_rows"]) == 1
    assert filtered["eligible_rows"][0]["shop"].id == sample_world["shop_a"].id



def test_comparison_page_and_csv_export(client, sample_world):
    v = sample_world["var_1kg"]
    upsert_shop_price(sample_world["shop_a"].id, v.id, 65.0, sample_world["owner"].id)
    res = client.get(f"/compare/{v.id}")
    assert res.status_code == 200
    assert b"Sona Masoori Rice" in res.data

    csv_res = client.get(f"/compare/{v.id}/export")
    assert csv_res.status_code == 200
    assert b"Exact Variant" in csv_res.data
