"""Tests verifying QA audit and platform smoke verification scripts succeed."""
from scripts.check_quality import run_quality_checks
from scripts.verify_platform import run_smoke_verification


def test_quality_audit_and_smoke_verifier_pass():
    assert run_quality_checks() == []
    res = run_smoke_verification()
    assert res["status"] == "ok" and res["checked_routes"] >= 7
