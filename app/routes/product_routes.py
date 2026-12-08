from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user

from extensions import db
from app.forms.product_forms import ProductForm, ProductVariantForm
from app.models.product import Product
from app.models.shop import Shop
from app.services.product_service import (
    add_variant_to_product,
    create_product_with_variant,
    get_all_active_categories,
    get_product_variant_summaries,
    search_products,
)
from app.services.shop_service import list_shops
from app.utils.decorators import shop_owner_required
from app.utils.route_helpers import build_product_cards
from app.utils.validators import sanitize_search_query, save_uploaded_file

product_bp = Blueprint("product", __name__, url_prefix="/products")


@product_bp.route("/")
def product_list():
    query = request.args.get("q", "")
    category_id = request.args.get("category_id", type=int)
    brand = request.args.get("brand", "")
    sort = request.args.get("sort", "name")

    products = search_products(query=query, category_id=category_id, brand=brand, sort=sort)
    categories = get_all_active_categories()
    brands = sorted(
        {p.brand for p in Product.query.filter_by(is_active=True).all() if p.brand}
    )

    product_cards = []
    for p in products:
        summaries = get_product_variant_summaries(p)
        lowest_summary = min(
            [s for s in summaries if s["lowest_listing"] is not None],
            key=lambda s: s["lowest_listing"].current_price,
            default=None,
        )
        product_cards.append(
            {
                "product": p,
                "variants": summaries,
                "lowest_summary": lowest_summary,
            }
        )

    return render_template(
        "products/product_list.html",
        product_cards=product_cards,
        categories=categories,
        brands=brands,
        selected_category=category_id,
        selected_brand=brand,
        selected_sort=sort,
        query=query,
    )


@product_bp.route("/search")
def search_results():
    query = sanitize_search_query(request.args.get("q", ""))
    category_id = request.args.get("category_id", type=int)
    area = sanitize_search_query(request.args.get("area", ""))

    products = search_products(query=query, category_id=category_id)
    shops = list_shops(query=query or area)
    categories = get_all_active_categories()

    product_cards = build_product_cards(products)
    return render_template(
        "products/search_results.html",
        query=query,
        area=area,
        selected_category=category_id,
        categories=categories,
        product_cards=product_cards,
        shops=shops,
    )


@product_bp.route("/add", methods=["GET", "POST"])
@shop_owner_required
def add_product():
    form = ProductForm()
    categories = get_all_active_categories()
    form.category_id.choices = [(c.id, c.name) for c in categories]

    if form.validate_on_submit():
        if not form.quantity_value.data:
            flash("Please provide a quantity for the primary variant.", "warning")
            return render_template("products/add_product.html", form=form)
        product = create_product_with_variant(
            {
                "name": form.name.data,
                "brand": form.brand.data,
                "category_id": form.category_id.data,
                "sku_code": form.sku_code.data,
                "description": form.description.data,
                "variant_name": form.variant_name.data,
                "quantity_value": form.quantity_value.data,
                "unit": form.unit.data,
                "packaging_type": form.packaging_type.data,
                "mrp": form.mrp.data,
            },
            created_by_id=current_user.id,
            image_file=form.image.data,
        )
        flash(f"Product '{product.display_title}' created with exact variant!", "success")
        return redirect(url_for("product.product_details", product_id=product.id))

    return render_template("products/add_product.html", form=form)


@product_bp.route("/<int:product_id>/edit", methods=["GET", "POST"])
@shop_owner_required
def edit_product(product_id: int):
    product = db.get_or_404(Product, product_id)
    form = ProductForm(obj=product)
    categories = get_all_active_categories()
    form.category_id.choices = [(c.id, c.name) for c in categories]

    if form.validate_on_submit():
        product.name = form.name.data.strip()
        product.brand = form.brand.data.strip()
        product.category_id = form.category_id.data
        product.sku_code = (form.sku_code.data or "").strip() or None
        product.description = (form.description.data or "").strip() or None
        if form.image.data and getattr(form.image.data, "filename", None):
            saved = save_uploaded_file(form.image.data, "product_images", prefix="prod")
            if saved:
                product.image_filename = saved
        db.session.commit()
        flash("Product details updated.", "success")
        return redirect(url_for("product.product_details", product_id=product.id))

    variant_form = ProductVariantForm()
    return render_template(
        "products/edit_product.html",
        form=form,
        variant_form=variant_form,
        product=product,
    )


@product_bp.route("/<int:product_id>/variants/add", methods=["POST"])
@shop_owner_required
def add_variant(product_id: int):
    product = db.get_or_404(Product, product_id)
    form = ProductVariantForm()
    if form.validate_on_submit():
        variant = add_variant_to_product(
            product,
            {
                "variant_name": form.variant_name.data,
                "quantity_value": form.quantity_value.data,
                "unit": form.unit.data,
                "packaging_type": form.packaging_type.data,
                "barcode": form.barcode.data,
                "mrp": form.mrp.data,
            },
            user_id=current_user.id,
        )
        flash(f"Added variant '{variant.variant_name}'.", "success")
    else:
        flash("Could not add variant. Please check pack size and unit.", "danger")
    return redirect(url_for("product.product_details", product_id=product.id))


@product_bp.route("/<int:product_id>")
def product_details(product_id: int):
    product = db.get_or_404(Product, product_id)
    variant_summaries = get_product_variant_summaries(product)
    variant_form = ProductVariantForm()
    return render_template(
        "products/product_details.html",
        product=product,
        variant_summaries=variant_summaries,
        variant_form=variant_form,
    )



@product_bp.route("/api/list")
def api_product_list():
    products = search_products(
        query=request.args.get("q", ""),
        category_id=request.args.get("category_id", type=int),
        brand=request.args.get("brand", ""),
        sort=request.args.get("sort", "name"),
    )
    return jsonify(
        {
            "count": len(products),
            "products": [
                {
                    "id": p.id,
                    "name": p.name,
                    "brand": p.brand,
                    "variant_count": len(p.active_variants),
                }
                for p in products
            ],
        }
    )



@product_bp.route("/api/brands")
def api_product_brands():
    brands = sorted({p.brand for p in Product.query.filter_by(is_active=True).all() if p.brand})
    return jsonify({"count": len(brands), "brands": brands})
