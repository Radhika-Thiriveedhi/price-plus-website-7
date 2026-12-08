"""Tests verifying QA audit and platform smoke verification scripts succeed."""
from scripts.check_quality import run_quality_checks
from scripts.verify_platform import run_smoke_verification


def test_quality_audit_and_smoke_verifier_pass():
    assert run_quality_checks() == []
    res = run_smoke_verification()
    assert res["status"] == "ok" and res["checked_routes"] >= 7


def test_contact_post_feedback(client):
    res = client.post(
        "/contact",
        data={"name": "Ananya", "email": "ananya@test.local", "topic": "Data", "message": "Great ledger!"},
        follow_redirects=True,
    )
    assert res.status_code == 200
    assert b"Thanks Ananya" in res.data
