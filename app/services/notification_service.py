from extensions import db
from app.models.activity_log import ActivityLog
from app.models.notification import Notification
from app.models.watchlist import Watchlist
from app.utils.currency import format_currency
from app.utils.date_helpers import utcnow


def create_notification(
    user_id: int,
    title: str,
    message: str,
    notification_type: str = "system",
    link_url: str = None,
    commit: bool = False,
) -> Notification:
    note = Notification(
        user_id=user_id,
        title=title[:140],
        message=message[:400],
        notification_type=notification_type,
        link_url=link_url,
        created_at=utcnow(),
    )
    db.session.add(note)
    if commit:
        db.session.commit()
    return note


def notify_watchlist_subscribers(
    variant_id: int,
    new_price: float,
    shop_name: str,
    currency: str = "INR",
    variant_label: str = "Watched item",
    link_url: str = None,
) -> int:
    """Alert customers following this exact variant when price drops or hits target."""
    watchers = Watchlist.query.filter_by(variant_id=variant_id, notify_on_drop=True).all()
    count = 0
    for item in watchers:
        profile = item.user.customer_profile if item.user else None
        if profile and not profile.notify_price_drops:
            continue
        if item.target_price is None or new_price <= item.target_price:
            target_text = (
                f" (below your target of {format_currency(item.target_price, currency)})"
                if item.target_price is not None
                else ""
            )
            create_notification(
                user_id=item.user_id,
                title=f"Price drop alert: {variant_label}",
                message=f"{shop_name} updated {variant_label} to {format_currency(new_price, currency)}{target_text}.",
                notification_type="price_drop",
                link_url=link_url or f"/compare/{variant_id}",
            )
            count += 1
    return count


def mark_notification_read(notification_id: int, user_id: int) -> bool:
    note = Notification.query.filter_by(id=notification_id, user_id=user_id).first()
    if not note:
        return False
    note.is_read = True
    db.session.commit()
    return True


def mark_all_read(user_id: int) -> int:
    updated = Notification.query.filter_by(user_id=user_id, is_read=False).update(
        {"is_read": True}
    )
    db.session.commit()
    return updated


def log_activity(
    user_id,
    action: str,
    entity_type: str,
    entity_id: int = None,
    details: str = None,
    ip_address: str = None,
    commit: bool = False,
) -> ActivityLog:
    entry = ActivityLog(
        user_id=user_id,
        action=action[:80],
        entity_type=entity_type[:64],
        entity_id=entity_id,
        details=(details or "")[:400],
        ip_address=ip_address,
        created_at=utcnow(),
    )
    db.session.add(entry)
    if commit:
        db.session.commit()
    return entry



def get_unread_notifications(user_id: int, limit: int = 20) -> list:
    """Return newest unread notifications for a user up to limit."""
    return (
        Notification.query.filter_by(user_id=user_id, is_read=False)
        .order_by(Notification.created_at.desc())
        .limit(max(1, int(limit)))
        .all()
    )
