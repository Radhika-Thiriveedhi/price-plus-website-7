from flask import Blueprint, abort, current_app, jsonify, render_template, request, send_file

from app.models.shop import Shop
from app.services.price_history_service import (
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

    shops = (
        Shop.query.filter_by(is_active=True, verification_status="approved")
        .order_by(Shop.name.asc())
        .all()
    )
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
