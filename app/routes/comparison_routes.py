from flask import Blueprint, abort, current_app, jsonify, redirect, render_template, request, send_file, url_for
from flask_login import current_user

from app.models.product import Product
from app.models.product_variant import ProductVariant
from app.models.watchlist import Watchlist
from app.services.comparison_service import (
    export_comparison_csv,
    get_cheapest_deals,
    get_variant_comparison,
)
from app.services.product_service import get_all_active_categories
from app.utils.route_helpers import get_active_variants

comparison_bp = Blueprint("comparison", __name__)


@comparison_bp.route("/compare")
def compare_index():
    variant_id = request.args.get("variant_id", type=int)
    if variant_id:
        return redirect(url_for("comparison.compare_variant", variant_id=variant_id))

    variants = get_active_variants()
    if variants:
        return redirect(url_for("comparison.compare_variant", variant_id=variants[0].id))
    return render_template("prices/price_comparison.html", comparison=None, all_variants=[])


@comparison_bp.route("/compare/<int:variant_id>")
def compare_variant(variant_id: int):
    area = (request.args.get("area") or "").strip()
    sort_by = request.args.get("sort", "price_asc")
    comparison = get_variant_comparison(variant_id, area_filter=area, sort_by=sort_by)
    if not comparison:
        abort(404)

    all_variants = get_active_variants()
    is_watched = False
    if current_user.is_authenticated:
        is_watched = (
            Watchlist.query.filter_by(user_id=current_user.id, variant_id=variant_id).first()
            is not None
        )

    return render_template(
        "prices/price_comparison.html",
        comparison=comparison,
        all_variants=all_variants,
        area=area,
        sort_by=sort_by,
        is_watched=is_watched,
    )


@comparison_bp.route("/compare/<int:variant_id>/export")
def export_comparison(variant_id: int):
    res = export_comparison_csv(variant_id, current_app.config["EXPORT_ROOT"])
    if not res:
        abort(404)
    filepath, filename = res
    return send_file(filepath, as_attachment=True, download_name=filename)


@comparison_bp.route("/cheapest-shops")
def cheapest_shops():
    category_id = request.args.get("category_id", type=int)
    area = (request.args.get("area") or "").strip()
    query = (request.args.get("q") or "").strip()

    deals = get_cheapest_deals(
        category_id=category_id,
        area=area or None,
        query=query or None,
        limit=40,
    )
    categories = get_all_active_categories()
    return render_template(
        "prices/cheapest_shops.html",
        deals=deals,
        categories=categories,
        selected_category=category_id,
        area=area,
        query=query,
    )



@comparison_bp.route("/compare/<int:variant_id>/api")
def compare_variant_api(variant_id: int):
    comp = get_variant_comparison(
        variant_id,
        area_filter=(request.args.get("area") or "").strip(),
        sort_by=request.args.get("sort", "price_asc"),
    )
    if not comp:
        return jsonify({"error": "Variant not found"}), 404
    return jsonify(
        {
            "variant_id": variant_id,
            "variant_label": comp["variant"].full_label,
            "lowest_price": comp["lowest_row"]["price"] if comp["lowest_row"] else None,
            "average_price": comp["average_price"],
            "max_savings": comp["max_savings"],
            "savings_percent": comp["savings_percent"],
            "eligible_count": len(comp["eligible_rows"]),
            "excluded_count": len(comp["excluded_rows"]),
        }
    )



@comparison_bp.route("/cheapest-shops/api")
def cheapest_shops_api():
    deals = get_cheapest_deals(
        category_id=request.args.get("category_id", type=int),
        area=(request.args.get("area") or "").strip() or None,
        query=(request.args.get("q") or "").strip() or None,
        limit=40,
    )
    return jsonify(
        {
            "count": len(deals),
            "deals": [
                {
                    "variant_id": d["variant"].id,
                    "product": d["product"].display_title,
                    "variant": d["variant"].variant_name,
                    "lowest_shop": d["lowest"]["shop"].name,
                    "lowest_price": d["lowest"]["price"],
                    "max_savings": d["max_savings"],
                }
                for d in deals
            ],
        }
    )
