from flask import Blueprint, abort, flash, redirect, request, url_for
from flask_login import current_user

from extensions import db
from app.models.shop_product import ShopProduct
from app.services.price_service import upsert_shop_price
from app.utils.decorators import shop_owner_required
from app.utils.permissions import can_update_shop_price

shop_product_bp = Blueprint("shop_product", __name__, url_prefix="/shop-products")


@shop_product_bp.route("/<int:listing_id>/toggle-stock", methods=["POST"])
@shop_owner_required
def toggle_stock(listing_id: int):
    listing = ShopProduct.query.get_or_404(listing_id)
    if not can_update_shop_price(current_user, listing.shop):
        abort(403)
    listing.in_stock = not listing.in_stock
    db.session.commit()
    state = "in stock" if listing.in_stock else "out of stock"
    flash(f"Marked {listing.variant.full_label} as {state}.", "info")
    return redirect(request.referrer or url_for("shop.shop_products", shop_id=listing.shop_id))


@shop_product_bp.route("/<int:listing_id>/quick-price", methods=["POST"])
@shop_owner_required
def quick_price_update(listing_id: int):
    listing = ShopProduct.query.get_or_404(listing_id)
    if not can_update_shop_price(current_user, listing.shop):
        abort(403)
    new_price = request.form.get("price")
    note = request.form.get("note", "Quick dashboard price update")
    try:
        upsert_shop_price(
            shop_id=listing.shop_id,
            variant_id=listing.variant_id,
            price=float(new_price),
            updated_by_id=current_user.id,
            in_stock=listing.in_stock,
            price_source="shop_owner",
            note=note,
            currency=listing.currency,
        )
        flash("Shop price updated and saved to price history.", "success")
    except (TypeError, ValueError) as exc:
        flash(str(exc), "danger")
    return redirect(request.referrer or url_for("shop.shop_products", shop_id=listing.shop_id))


@shop_product_bp.route("/<int:listing_id>/delete", methods=["POST"])
@shop_owner_required
def deactivate_listing(listing_id: int):
    listing = ShopProduct.query.get_or_404(listing_id)
    if not can_update_shop_price(current_user, listing.shop):
        abort(403)
    listing.is_active = False
    db.session.commit()
    flash("Listing archived from active shelf catalog.", "info")
    return redirect(request.referrer or url_for("shop.shop_products", shop_id=listing.shop_id))
