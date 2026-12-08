from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app.models.product import Product
from app.models.product_variant import ProductVariant
from app.models.watchlist import Watchlist
from app.utils.route_helpers import get_active_variants
from app.services.watchlist_service import (
    add_or_update_watchlist,
    get_user_watchlist_with_prices,
    remove_from_watchlist,
)

watchlist_bp = Blueprint("watchlist", __name__, url_prefix="/watchlist")


@watchlist_bp.route("/")
@login_required
def index():
    items = get_user_watchlist_with_prices(current_user.id)
    return render_template("watchlist/watchlist.html", items=items)


@watchlist_bp.route("/add", methods=["GET", "POST"])
@login_required
def add_watchlist():
    variants = get_active_variants()
    preselect = request.args.get("variant_id", type=int)

    if request.method == "POST":
        variant_id = request.form.get("variant_id", type=int)
        target_raw = (request.form.get("target_price") or "").strip()
        notify_on_drop = request.form.get("notify_on_drop") == "on"
        notes = request.form.get("notes", "")
        try:
            target_val = float(target_raw) if target_raw else None
            add_or_update_watchlist(
                user_id=current_user.id,
                variant_id=variant_id,
                target_price=target_val,
                notify_on_drop=notify_on_drop,
                notes=notes,
            )
            flash("Added item to your price watchlist.", "success")
            return redirect(url_for("watchlist.index"))
        except (TypeError, ValueError) as exc:
            flash(str(exc), "danger")

    return render_template(
        "watchlist/add_watchlist.html",
        variants=variants,
        preselect=preselect,
    )


@watchlist_bp.route("/quick-toggle/<int:variant_id>", methods=["POST"])
@login_required
def quick_toggle(variant_id: int):
    existing = Watchlist.query.filter_by(
        user_id=current_user.id, variant_id=variant_id
    ).first()
    if existing:
        remove_from_watchlist(current_user.id, existing.id)
        flash("Removed from your watchlist.", "info")
    else:
        add_or_update_watchlist(current_user.id, variant_id)
        flash("Added to your watchlist! You will be alerted on price drops.", "success")
    return redirect(request.referrer or url_for("comparison.compare_variant", variant_id=variant_id))


@watchlist_bp.route("/<int:watchlist_id>/remove", methods=["POST"])
@login_required
def remove_item(watchlist_id: int):
    if remove_from_watchlist(current_user.id, watchlist_id):
        flash("Item removed from watchlist.", "info")
    else:
        flash("Watchlist item not found.", "warning")
    return redirect(url_for("watchlist.index"))



@watchlist_bp.route("/api/list")
@login_required
def api_watchlist_list():
    items = get_user_watchlist_with_prices(current_user.id)
    return jsonify(
        {
            "count": len(items),
            "items": [
                {
                    "id": it["watchlist"].id,
                    "variant": it["variant"].full_label,
                    "target_price": it["watchlist"].target_price,
                    "lowest_price": it["lowest"]["price"] if it["lowest"] else None,
                    "below_target": it["below_target"],
                }
                for it in items
            ],
        }
    )
