from flask import Blueprint, redirect, render_template, url_for
from flask_login import current_user, login_required

from app.models.activity_log import ActivityLog
from app.models.price_report import PriceReport
from app.models.shop import Shop
from app.services.comparison_service import get_cheapest_deals
from app.services.price_service import get_shop_inventory
from app.services.report_service import get_platform_overview_metrics
from app.services.watchlist_service import get_user_watchlist_with_prices
from app.utils.date_helpers import get_price_freshness
from app.utils.decorators import admin_required, shop_owner_required
from app.utils.permissions import get_user_managed_shops

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")


@dashboard_bp.route("/")
@login_required
def index():
    if current_user.is_admin:
        return redirect(url_for("dashboard.admin_dashboard"))
    if current_user.is_shop_owner:
        return redirect(url_for("dashboard.shop_owner_dashboard"))
    return redirect(url_for("dashboard.customer_dashboard"))


@dashboard_bp.route("/customer")
@login_required
def customer_dashboard():
    watchlist_items = get_user_watchlist_with_prices(current_user.id)
    my_reports = (
        PriceReport.query.filter_by(reporter_id=current_user.id)
        .order_by(PriceReport.created_at.desc())
        .limit(8)
        .all()
    )
    annotated_reports = [
        {"report": r, "freshness": get_price_freshness(r.observed_date)}
        for r in my_reports
    ]
    area = (
        current_user.customer_profile.neighborhood
        if current_user.customer_profile
        else None
    )
    nearby_deals = get_cheapest_deals(area=area, limit=6)
    if not nearby_deals:
        nearby_deals = get_cheapest_deals(limit=6)
    from app.models.notification import Notification

    notifications = (
        Notification.query.filter_by(user_id=current_user.id)
        .order_by(Notification.created_at.desc())
        .limit(5)
        .all()
    )
    return render_template(
        "dashboard/customer_dashboard.html",
        watchlist_items=watchlist_items,
        my_reports=annotated_reports,
        nearby_deals=nearby_deals,
        notifications=notifications,
    )


@dashboard_bp.route("/shop-owner")
@shop_owner_required
def shop_owner_dashboard():
    managed_shops = get_user_managed_shops(current_user)
    shop_ids = [s.id for s in managed_shops]
    selected_shop = managed_shops[0] if managed_shops else None
    inventory = get_shop_inventory(selected_shop.id) if selected_shop else []

    freshness_summary = {"recent": 0, "needs_confirmation": 0, "stale": 0}
    for row in inventory:
        freshness_summary[row["freshness"]["tier"]] += 1

    incoming_reports = []
    if shop_ids:
        incoming_reports = (
            PriceReport.query.filter(PriceReport.shop_id.in_(shop_ids))
            .order_by(PriceReport.created_at.desc())
            .limit(10)
            .all()
        )
    annotated_reports = [
        {"report": r, "freshness": get_price_freshness(r.observed_date)}
        for r in incoming_reports
    ]
    return render_template(
        "dashboard/shop_owner_dashboard.html",
        managed_shops=managed_shops,
        selected_shop=selected_shop,
        inventory=inventory,
        freshness_summary=freshness_summary,
        incoming_reports=annotated_reports,
    )


@dashboard_bp.route("/admin")
@admin_required
def admin_dashboard():
    metrics = get_platform_overview_metrics()
    pending_shops = (
        Shop.query.filter_by(verification_status="pending")
        .order_by(Shop.created_at.desc())
        .all()
    )
    queue_reports = (
        PriceReport.query.filter(
            PriceReport.status.in_(["pending", "confirmed", "flagged"])
        )
        .order_by(PriceReport.flag_count.desc(), PriceReport.confirm_count.desc(), PriceReport.created_at.desc())
        .limit(10)
        .all()
    )
    recent_logs = (
        ActivityLog.query.order_by(ActivityLog.created_at.desc()).limit(12).all()
    )
    return render_template(
        "dashboard/admin_dashboard.html",
        metrics=metrics,
        pending_shops=pending_shops,
        queue_reports=queue_reports,
        recent_logs=recent_logs,
    )
