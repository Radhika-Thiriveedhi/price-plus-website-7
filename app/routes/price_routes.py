from flask import Blueprint, abort, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user

from extensions import db
from app.forms.price_forms import ShopPriceForm
from app.models.product import Product
from app.models.product_variant import ProductVariant
from app.models.shop import Shop
from app.models.shop_product import ShopProduct
from app.services.price_service import upsert_shop_price
from app.utils.date_helpers import get_price_freshness
from app.utils.decorators import shop_owner_required
from app.utils.permissions import can_update_shop_price, get_user_managed_shops
from app.utils.route_helpers import get_active_variants, get_approved_shops, prefill_shop_variant_select

price_bp = Blueprint("price", __name__, url_prefix="/prices")


def _apply_verified_price_form(form, shop_id: int, variant_id: int):
    return upsert_shop_price(
        shop_id=shop_id,
        variant_id=variant_id,
        price=form.current_price.data,
        updated_by_id=current_user.id,
        in_stock=form.in_stock.data,
        price_source="shop_owner",
        verification_status="verified",
        note=form.notes.data,
        currency=form.currency.data,
    )


@price_bp.route("/")
def price_list():
    query = (request.args.get("q") or "").strip().lower()
    freshness_filter = request.args.get("freshness", "")
    shop_id = request.args.get("shop_id", type=int)

    q = (
        ShopProduct.query.join(Shop, Shop.id == ShopProduct.shop_id)
        .join(ProductVariant, ProductVariant.id == ShopProduct.variant_id)
        .join(Product, Product.id == ProductVariant.product_id)
        .filter(
            ShopProduct.is_active.is_(True),
            Shop.is_active.is_(True),
            Shop.verification_status == "approved",
        )
        .order_by(ShopProduct.last_updated_at.desc())
    )
    if shop_id:
        q = q.filter(ShopProduct.shop_id == shop_id)

    rows = []
    for sp in q.all():
        haystack = f"{sp.variant.product.display_title} {sp.variant.variant_name} {sp.shop.name} {sp.shop.neighborhood}".lower()
        if query and query not in haystack:
            continue
        fresh = get_price_freshness(sp.last_updated_at)
        if freshness_filter and fresh["tier"] != freshness_filter:
            continue
        rows.append({"listing": sp, "freshness": fresh})

    shops = get_approved_shops()
    return render_template(
        "prices/price_list.html",
        rows=rows,
        shops=shops,
        query=request.args.get("q", ""),
        freshness_filter=freshness_filter,
        selected_shop=shop_id,
    )


@price_bp.route("/add", methods=["GET", "POST"])
@shop_owner_required
def add_price():
    form = ShopPriceForm()
    managed_shops = get_user_managed_shops(current_user)
    if not managed_shops:
        flash("Register or get assigned to a shop before listing prices.", "warning")
        return redirect(url_for("shop.add_shop"))

    form.shop_id.choices = [(s.id, f"{s.name} ({s.neighborhood})") for s in managed_shops]
    form.variant_id.choices = [(v.id, v.full_label) for v in get_active_variants()]
    prefill_shop_variant_select(form)

    if form.validate_on_submit():
        shop = db.get_or_404(Shop, form.shop_id.data)
        if not can_update_shop_price(current_user, shop):
            abort(403)
        try:
            listing = _apply_verified_price_form(form, form.shop_id.data, form.variant_id.data)
            flash(
                f"Saved verified price for {listing.variant.full_label} at {shop.name}.",
                "success",
            )
            return redirect(url_for("comparison.compare_variant", variant_id=listing.variant_id))
        except ValueError as exc:
            flash(str(exc), "danger")

    return render_template("prices/add_price.html", form=form)


@price_bp.route("/update/<int:listing_id>", methods=["GET", "POST"])
@shop_owner_required
def update_price(listing_id: int):
    listing = db.get_or_404(ShopProduct, listing_id)
    if not can_update_shop_price(current_user, listing.shop):
        abort(403)

    form = ShopPriceForm(obj=listing)
    managed_shops = get_user_managed_shops(current_user)
    form.shop_id.choices = [(s.id, f"{s.name} ({s.neighborhood})") for s in managed_shops]
    form.variant_id.choices = [(listing.variant.id, listing.variant.full_label)]

    if form.validate_on_submit():
        try:
            _apply_verified_price_form(form, listing.shop_id, listing.variant_id)
            flash("Listing price updated and recorded in price history.", "success")
            return redirect(url_for("shop.shop_products", shop_id=listing.shop_id))
        except ValueError as exc:
            flash(str(exc), "danger")

    return render_template("prices/update_price.html", form=form, listing=listing)



@price_bp.route("/api/list")
def api_price_list():
    shop_id = request.args.get("shop_id", type=int)
    fresh_filter = request.args.get("freshness", "")
    q = (
        ShopProduct.query.join(Shop, Shop.id == ShopProduct.shop_id)
        .filter(
            ShopProduct.is_active.is_(True),
            Shop.is_active.is_(True),
            Shop.verification_status == "approved",
        )
        .order_by(ShopProduct.last_updated_at.desc())
    )
    if shop_id:
        q = q.filter(ShopProduct.shop_id == shop_id)
    rows = []
    for sp in q.all():
        fresh = get_price_freshness(sp.last_updated_at)
        if fresh_filter and fresh["tier"] != fresh_filter:
            continue
        rows.append(
            {
                "id": sp.id,
                "shop": sp.shop.name,
                "variant": sp.variant.full_label,
                "price": sp.current_price,
                "currency": sp.currency,
                "in_stock": sp.in_stock,
                "freshness_tier": fresh["tier"],
            }
        )
    return jsonify({"count": len(rows), "listings": rows})
