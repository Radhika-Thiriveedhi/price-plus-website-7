from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user

from extensions import db
from app.forms.category_forms import CategoryForm
from app.models.activity_log import ActivityLog
from app.models.category import Category
from app.models.price_report import PriceReport
from app.models.product import Product
from app.models.shop import Shop
from app.models.user import User
from app.services.notification_service import log_activity
from app.services.shop_service import update_shop_verification
from app.services.verification_service import review_price_report
from app.utils.constants import ALL_ROLES
from app.utils.date_helpers import get_price_freshness
from app.utils.decorators import admin_required
from app.utils.location_helpers import slugify
from app.utils.route_helpers import annotate_price_reports, query_filtered_price_reports

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/users")
@admin_required
def users():
    role_filter = request.args.get("role", "")
    q = User.query.order_by(User.created_at.desc())
    if role_filter in ALL_ROLES:
        q = q.filter(User.role == role_filter)
    return render_template(
        "admin/users.html",
        users=q.all(),
        role_filter=role_filter,
        all_roles=ALL_ROLES,
    )


@admin_bp.route("/users/<int:user_id>/toggle-active", methods=["POST"])
@admin_required
def toggle_user_active(user_id: int):
    user = db.get_or_404(User, user_id)
    if user.id == current_user.id:
        flash("You cannot deactivate your own admin account.", "warning")
        return redirect(url_for("admin.users"))
    user.is_active = not user.is_active
    log_activity(
        current_user.id,
        "toggle_user_status",
        "User",
        user.id,
        f"Set {user.username} active={user.is_active}",
    )
    db.session.commit()
    flash(f"Updated status for {user.full_name}.", "success")
    return redirect(url_for("admin.users"))


@admin_bp.route("/users/<int:user_id>/role", methods=["POST"])
@admin_required
def update_user_role(user_id: int):
    user = db.get_or_404(User, user_id)
    new_role = request.form.get("role", "")
    if new_role not in ALL_ROLES:
        flash("Invalid role selected.", "danger")
        return redirect(url_for("admin.users"))
    if user.id == current_user.id and new_role != "admin":
        flash("Cannot downgrade your own active admin session.", "warning")
        return redirect(url_for("admin.users"))
    user.role = new_role
    log_activity(
        current_user.id,
        "change_user_role",
        "User",
        user.id,
        f"Changed {user.username} role to {new_role}",
    )
    db.session.commit()
    flash(f"Updated {user.full_name}'s role to {user.role_label}.", "success")
    return redirect(url_for("admin.users"))


@admin_bp.route("/shops")
@admin_required
def shops():
    status_filter = request.args.get("status", "")
    q = Shop.query.order_by(Shop.created_at.desc())
    if status_filter:
        q = q.filter(Shop.verification_status == status_filter)
    return render_template("admin/shops.html", shops=q.all(), status_filter=status_filter)


@admin_bp.route("/shops/<int:shop_id>/status", methods=["POST"])
@admin_required
def shop_status(shop_id: int):
    shop = db.get_or_404(Shop, shop_id)
    new_status = request.form.get("status", "")
    reason = request.form.get("reason", "")
    if new_status not in {"approved", "rejected", "pending", "suspended"}:
        flash("Invalid shop status.", "danger")
        return redirect(url_for("admin.shops"))
    update_shop_verification(shop, new_status, current_user.id, reason=reason)
    flash(f"Shop '{shop.name}' marked as {new_status}.", "success")
    return redirect(request.referrer or url_for("admin.shops"))


@admin_bp.route("/products")
@admin_required
def products():
    items = Product.query.order_by(Product.created_at.desc()).all()
    return render_template("admin/products.html", products=items)


@admin_bp.route("/products/<int:product_id>/toggle", methods=["POST"])
@admin_required
def toggle_product(product_id: int):
    product = db.get_or_404(Product, product_id)
    product.is_active = not product.is_active
    log_activity(
        current_user.id,
        "toggle_product",
        "Product",
        product.id,
        f"Set {product.display_title} active={product.is_active}",
    )
    db.session.commit()
    flash(f"Updated product '{product.display_title}'.", "success")
    return redirect(url_for("admin.products"))


@admin_bp.route("/categories", methods=["GET", "POST"])
@admin_required
def categories():
    form = CategoryForm()
    if form.validate_on_submit():
        name = form.name.data.strip()
        if Category.query.filter(Category.name.ilike(name)).first():
            flash("A category with that name already exists.", "warning")
        else:
            cat = Category(
                name=name,
                slug=slugify(name),
                description=(form.description.data or "").strip() or None,
                icon_name=form.icon_name.data,
                display_order=form.display_order.data or 10,
                is_active=bool(form.is_active.data),
            )
            db.session.add(cat)
            db.session.flush()
            log_activity(
                current_user.id, "create_category", "Category", cat.id, f"Added category {cat.name}"
            )
            db.session.commit()
            flash(f"Category '{cat.name}' created.", "success")
            return redirect(url_for("admin.categories"))

    all_cats = Category.query.order_by(Category.display_order.asc(), Category.name.asc()).all()
    return render_template("admin/categories.html", categories=all_cats, form=form)


@admin_bp.route("/categories/<int:category_id>/toggle", methods=["POST"])
@admin_required
def toggle_category(category_id: int):
    cat = db.get_or_404(Category, category_id)
    cat.is_active = not cat.is_active
    db.session.commit()
    flash(f"Category '{cat.name}' status updated.", "info")
    return redirect(url_for("admin.categories"))


@admin_bp.route("/price-reports")
@admin_required
def price_reports():
    status = request.args.get("status", "")
    reports = query_filtered_price_reports(status=status)
    return render_template("admin/price_reports.html", reports=reports, selected_status=status)


@admin_bp.route("/verification-queue")
@admin_required
def verification_queue():
    queue = (
        PriceReport.query.filter(
            PriceReport.status.in_(["pending", "confirmed", "flagged"])
        )
        .order_by(
            PriceReport.flag_count.desc(),
            PriceReport.confirm_count.desc(),
            PriceReport.created_at.asc(),
        )
        .all()
    )
    annotated = annotate_price_reports(queue)
    return render_template("admin/verification_queue.html", reports=annotated)


@admin_bp.route("/verification-queue/<int:report_id>/decide", methods=["POST"])
@admin_required
def decide_report(report_id: int):
    decision = request.form.get("decision", "")
    reason = request.form.get("reason", "")
    apply_price = request.form.get("apply_to_shop_price", "1") == "1"
    try:
        review_price_report(
            report_id=report_id,
            reviewer_id=current_user.id,
            decision=decision,
            reason=reason,
            apply_to_shop_price=apply_price,
        )
        flash(f"Report #{report_id} marked as {decision}.", "success")
    except ValueError as exc:
        flash(str(exc), "danger")
    return redirect(request.referrer or url_for("admin.verification_queue"))


@admin_bp.route("/activity-logs")
@admin_required
def activity_logs():
    logs = ActivityLog.query.order_by(ActivityLog.created_at.desc()).limit(150).all()
    return render_template("admin/activity_logs.html", logs=logs)



@admin_bp.route("/api/overview")
@admin_required
def api_admin_overview():
    from app.services.report_service import get_platform_overview_metrics

    return jsonify(
        {
            "metrics": get_platform_overview_metrics(),
            "pending_shops": Shop.query.filter_by(verification_status="pending").count(),
            "open_reports": PriceReport.query.filter(
                PriceReport.status.in_(["pending", "confirmed", "flagged"])
            ).count(),
        }
    )



@admin_bp.route("/api/activity-logs")
@admin_required
def api_activity_logs():
    limit = max(1, min(200, request.args.get("limit", default=50, type=int)))
    logs = ActivityLog.query.order_by(ActivityLog.created_at.desc()).limit(limit).all()
    return jsonify(
        {
            "count": len(logs),
            "logs": [
                {
                    "id": lg.id,
                    "action": lg.action,
                    "entity_type": lg.entity_type,
                    "entity_id": lg.entity_id,
                    "details": lg.details,
                }
                for lg in logs
            ],
        }
    )
