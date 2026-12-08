"""Contributor E2E regression covering community drops and reporting stats APIs."""
from app.services.price_service import upsert_shop_price
from app.services.verification_service import submit_price_report


def test_community_drops_and_report_summary_workflow(client, sample_world):
    v = sample_world["var_1kg"]
    upsert_shop_price(sample_world["shop_a"].id, v.id, 72.0, sample_world["owner"].id)
    upsert_shop_price(sample_world["shop_a"].id, v.id, 62.0, sample_world["owner"].id)
    submit_price_report(sample_world["shop_b"].id, v.id, sample_world["cust1"].id, 60.0)

    drops = client.get("/price-history/api/recent-drops").get_json()
    summary = client.get("/price-reports/api/summary").get_json()
    assert drops["count"] == 1
    assert summary["breakdown"]["pending"] == 1


def test_qa_scripts_pass_with_all_contributions():
    from scripts.check_quality import run_quality_checks
    from scripts.verify_platform import run_smoke_verification

    assert run_quality_checks() == []
    assert run_smoke_verification()["status"] == "ok"
