"""Tests for unread notification fetching."""
from app.services.notification_service import (
    create_notification,
    get_unread_notifications,
    mark_all_read,
)
from extensions import db


def test_get_unread_notifications_limit_and_reset(sample_world):
    cid = sample_world["cust1"].id
    for i in range(4):
        create_notification(cid, f"T{i}", f"M{i}")
    db.session.commit()
    assert len(get_unread_notifications(cid, limit=2)) == 2
    assert len(get_unread_notifications(cid, limit=10)) == 4
    mark_all_read(cid)
    assert get_unread_notifications(cid) == []
