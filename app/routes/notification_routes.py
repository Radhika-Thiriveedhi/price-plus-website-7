from flask import Blueprint, flash, redirect, render_template, url_for
from flask_login import current_user, login_required

from app.models.notification import Notification
from app.services.notification_service import mark_all_read, mark_notification_read

notification_bp = Blueprint("notification", __name__, url_prefix="/notifications")


@notification_bp.route("/")
@login_required
def list_notifications():
    notes = (
        Notification.query.filter_by(user_id=current_user.id)
        .order_by(Notification.created_at.desc())
        .all()
    )
    return render_template("notifications/notification_list.html", notifications=notes)


@notification_bp.route("/<int:notification_id>/read", methods=["POST"])
@login_required
def read_notification(notification_id: int):
    note = Notification.query.filter_by(
        id=notification_id, user_id=current_user.id
    ).first_or_404()
    mark_notification_read(notification_id, current_user.id)
    if note.link_url:
        return redirect(note.link_url)
    return redirect(url_for("notification.list_notifications"))


@notification_bp.route("/read-all", methods=["POST"])
@login_required
def read_all():
    count = mark_all_read(current_user.id)
    flash(f"Marked {count} notification(s) as read.", "info")
    return redirect(url_for("notification.list_notifications"))
