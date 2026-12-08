from flask import Blueprint, abort, current_app, jsonify, render_template, request, send_file

from app.utils.route_helpers import get_approved_shops
from app.services.price_history_service import (
    get_recent_price_drops,
    export_price_history_csv,
    get_variant_price_history,
)

price_history_bp = Blueprint("price_history", __name__, url_prefix="/price-history")


@price_history_bp.route("/<int:variant_id>")
def product_price_history(variant_id: int):
    shop_id = request.args.get("shop_id", type=int)
    days = request.args.get("days", default=90, type=int)
    history = get_variant_price_history(variant_id, shop_id=shop_id, days=days)
    if not history:
        abort(404)

    shops = get_approved_shops()
    return render_template(
        "price_history/product_price_history.html",
        history=history,
        shops=shops,
        selected_shop=shop_id,
        days=days,
    )


@price_history_bp.route("/<int:variant_id>/trend")
def price_trend(variant_id: int):
    days = request.args.get("days", default=90, type=int)
    history = get_variant_price_history(variant_id, days=days)
    if not history:
        abort(404)
    return render_template(
        "price_history/price_trend.html",
        history=history,
        days=days,
    )


@price_history_bp.route("/<int:variant_id>/data")
def price_history_json(variant_id: int):
    shop_id = request.args.get("shop_id", type=int)
    days = request.args.get("days", default=90, type=int)
    history = get_variant_price_history(variant_id, shop_id=shop_id, days=days)
    if not history:
        return jsonify({"error": "Not found"}), 404
    return jsonify(
        {
            "variant": history["variant"].full_label,
            "series": history["series"],
            "stats": history["stats"],
        }
    )


@price_history_bp.route("/<int:variant_id>/export")
def export_history(variant_id: int):
    res = export_price_history_csv(variant_id, current_app.config["EXPORT_ROOT"])
    if not res:
        abort(404)
    filepath, filename = res
    return send_file(filepath, as_attachment=True, download_name=filename)



@price_history_bp.route("/api/recent-drops")
def recent_drops_api():
    days = request.args.get("days", default=30, type=int)
    limit = request.args.get("limit", default=10, type=int)
    drops = get_recent_price_drops(days=days, limit=limit)
    return jsonify({"count": len(drops), "drops": drops})
