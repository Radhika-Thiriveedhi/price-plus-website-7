import os
from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    send_from_directory,
    url_for,
)

from app.models.price_report import PriceReport
from app.models.product import Product
from app.models.shop import Shop
from app.services.comparison_service import get_cheapest_deals
from app.services.product_service import get_all_active_categories
from app.services.report_service import get_platform_overview_metrics
from app.utils.date_helpers import get_price_freshness
from app.utils.validators import resolve_safe_file

home_bp = Blueprint("home", __name__)

ALLOWED_MEDIA_FOLDERS = {"product_images", "price_evidence", "shop_documents"}


@home_bp.route("/")
def index():
    categories = get_all_active_categories()
    deals = get_cheapest_deals(limit=8)
    featured_shops = (
        Shop.query.filter_by(is_active=True, verification_status="approved")
        .order_by(Shop.created_at.asc())
        .limit(6)
        .all()
    )
    recent_reports = (
        PriceReport.query.order_by(PriceReport.created_at.desc()).limit(5).all()
    )
    annotated_reports = [
        {
            "report": r,
            "freshness": get_price_freshness(r.observed_date),
        }
        for r in recent_reports
    ]
    metrics = get_platform_overview_metrics()
    featured_products = (
        Product.query.filter_by(is_active=True).order_by(Product.created_at.desc()).limit(6).all()
    )
    return render_template(
        "index.html",
        categories=categories,
        deals=deals,
        featured_shops=featured_shops,
        recent_reports=annotated_reports,
        metrics=metrics,
        featured_products=featured_products,
    )


@home_bp.route("/about")
def about():
    recent_days = current_app.config.get("FRESHNESS_RECENT_DAYS", 3)
    confirm_days = current_app.config.get("FRESHNESS_NEEDS_CONFIRMATION_DAYS", 7)
    return render_template(
        "about.html",
        recent_days=recent_days,
        confirm_days=confirm_days,
    )


@home_bp.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        email = (request.form.get("email") or "").strip()
        topic = (request.form.get("topic") or "General").strip()
        message = (request.form.get("message") or "").strip()
        if not name or not email or not message:
            flash("Please complete your name, email, and message before sending.", "warning")
        else:
            flash(
                f"Thanks {name}! Your {topic.lower()} message was logged for our local PricePulse team.",
                "success",
            )
            return redirect(url_for("home.contact"))
    return render_template("contact.html")


@home_bp.route("/media/<folder>/<path:filename>")
def media_file(folder: str, filename: str):
    if folder not in ALLOWED_MEDIA_FOLDERS:
        abort(404)
    directory = os.path.join(current_app.config["UPLOAD_ROOT"], folder)
    safe_target = resolve_safe_file(directory, filename)
    if not safe_target:
        abort(404)
    return send_from_directory(os.path.realpath(directory), os.path.relpath(safe_target, os.path.realpath(directory)))


@home_bp.route("/health")
def health():
    return jsonify({"status": "ok", "application": "PricePulse"})



@home_bp.route("/api/stats")
def api_stats():
    metrics = get_platform_overview_metrics()
    return jsonify({"status": "ok", "metrics": metrics})
