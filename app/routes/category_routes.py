from flask import Blueprint, render_template

from app.models.category import Category
from app.services.product_service import get_all_active_categories
from app.utils.route_helpers import build_product_cards

category_bp = Blueprint("category", __name__, url_prefix="/categories")


@category_bp.route("/")
def category_list():
    categories = get_all_active_categories()
    return render_template("categories/category_list.html", categories=categories)


@category_bp.route("/<slug>")
def category_products(slug: str):
    category = Category.query.filter_by(slug=slug, is_active=True).first_or_404()
    products = category.products.filter_by(is_active=True).order_by("name").all()
    cards = build_product_cards(products)
    return render_template(
        "categories/category_products.html",
        category=category,
        product_cards=cards,
    )
