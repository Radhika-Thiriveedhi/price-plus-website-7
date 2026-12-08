"""Tests for community report status breakdown helpers."""
from app.services.verification_service import (
    get_report_status_breakdown,
    review_price_report,
    submit_price_report,
)


def test_report_status_breakdown_counts(sample_world):
    r1 = submit_price_report(sample_world["shop_a"].id, sample_world["var_1kg"].id, sample_world["cust1"].id, 60.0)
    r2 = submit_price_report(sample_world["shop_b"].id, sample_world["var_1kg"].id, sample_world["cust2"].id, 62.0)
    review_price_report(r2.id, sample_world["admin"].id, "approved", apply_to_shop_price=False)
    breakdown = get_report_status_breakdown()
    assert breakdown["pending"] == 1
    assert breakdown["approved"] == 1


def test_report_summary_json_api(client, sample_world):
    submit_price_report(sample_world["shop_a"].id, sample_world["var_1kg"].id, sample_world["cust1"].id, 61.0)
    res = client.get("/price-reports/api/summary")
    assert res.status_code == 200
    assert res.get_json()["total"] == 1
