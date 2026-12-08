"""Phase 2 full regression gate combining admin moderation and public APIs."""
from tests.conftest import login_as


def test_admin_user_moderation_and_public_api_consistency(client, sample_world):
    cust2 = sample_world["cust2"]
    login_as(client, "admin@test.local")

    assert client.post(f"/admin/users/{cust2.id}/toggle-active", follow_redirects=True).status_code == 200
    assert client.post(f"/admin/users/{cust2.id}/role", data={"role": "shop_owner"}, follow_redirects=True).status_code == 200
    assert client.get("/admin/api/overview").status_code == 200
    assert client.get("/reports/api/summary").status_code == 200


def test_admin_cannot_self_deactivate(client, sample_world):
    admin = sample_world["admin"]
    login_as(client, "admin@test.local")
    res = client.post(f"/admin/users/{admin.id}/toggle-active", follow_redirects=True)
    assert b"cannot deactivate your own admin account" in res.data
