"""RBAC and payload tests for /admin/api/activity-logs."""
from tests.conftest import login_as


def test_admin_activity_logs_api(client, sample_world):
    login_as(client, "owner@test.local")
    assert client.get("/admin/api/activity-logs").status_code == 403

    login_as(client, "admin@test.local")
    res = client.get("/admin/api/activity-logs?limit=10")
    assert res.status_code == 200
    assert "logs" in res.get_json()
