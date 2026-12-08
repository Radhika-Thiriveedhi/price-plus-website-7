from flask import Blueprint, abort, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user

from extensions import db
from app.forms.shop_forms import ShopForm
from app.models.price_report import PriceReport
from app.models.shop import Shop
from app.services.notification_service import log_activity
from app.services.price_service import get_shop_inventory
from app.services.shop_service import create_shop, get_shop_neighborhood_counts, list_shops
from app.utils.constants import SHOP_TYPE_CHOICES
from app.utils.date_helpers import get_price_freshness
from app.utils.decorators import shop_owner_required
from app.utils.permissions import can_manage_shop
from app.utils.route_helpers import annotate_price_reports, extract_shop_form_data, get_approved_shops
from app.utils.validators import save_uploaded_file

shop_bp = Blueprint("shop", __name__, url_prefix="/shops")


@shop_bp.route("/")
def shop_list():
    query = request.args.get("q", "")
    neighborhood = request.args.get("neighborhood", "")
    shop_type = request.args.get("shop_type", "")
    shops = list_shops(query=query, neighborhood=neighborhood, shop_type=shop_type)

    neighborhoods = sorted({s.neighborhood for s in get_approved_shops() if s.neighborhood})
    return render_template(
        "shops/shop_list.html",
        shops=shops,
        neighborhoods=neighborhoods,
        shop_types=[c[0] for c in SHOP_TYPE_CHOICES],
        query=query,
        selected_neighborhood=neighborhood,
        selected_type=shop_type,
    )


@shop_bp.route("/add", methods=["GET", "POST"])
@shop_owner_required
def add_shop():
    form = ShopForm()
    if form.validate_on_submit():
        auto_approve = current_user.is_admin
        shop = create_shop(
            extract_shop_form_data(form, include_geo=True),
            owner_id=current_user.id,
            document_file=form.document.data,
            auto_approve=auto_approve,
        )
        msg = (
            f"Shop '{shop.name}' added and published."
            if auto_approve
            else f"Shop '{shop.name}' submitted for administrator verification."
        )
        flash(msg, "success")
        return redirect(url_for("shop.shop_details", shop_id=shop.id))

    return render_template("shops/add_shop.html", form=form)


@shop_bp.route("/<int:shop_id>")
def shop_details(shop_id: int):
    shop = db.get_or_404(Shop, shop_id)
    if (
        shop.verification_status != "approved"
        and not can_manage_shop(current_user, shop)
    ):
        abort(403)

    inventory = get_shop_inventory(shop.id)
    reports = (
        PriceReport.query.filter_by(shop_id=shop.id)
        .order_by(PriceReport.created_at.desc())
        .limit(6)
        .all()
    )
    annotated_reports = annotate_price_reports(reports)
    return render_template(
        "shops/shop_details.html",
        shop=shop,
        inventory=inventory,
        recent_reports=annotated_reports,
        can_manage=can_manage_shop(current_user, shop),
    )


@shop_bp.route("/<int:shop_id>/edit", methods=["GET", "POST"])
@shop_owner_required
def edit_shop(shop_id: int):
    shop = db.get_or_404(Shop, shop_id)
    if not can_manage_shop(current_user, shop):
        abort(403)

    form = ShopForm(obj=shop)
    if form.validate_on_submit():
        shop.name = form.name.data.strip()
        shop.shop_type = form.shop_type.data
        shop.description = (form.description.data or "").strip() or None
        shop.address_line = form.address_line.data.strip()
        shop.neighborhood = form.neighborhood.data.strip()
        shop.city = form.city.data.strip()
        shop.pincode = form.pincode.data.strip()
        shop.phone = form.phone.data.strip()
        shop.email = (form.email.data or "").strip() or None
        shop.opening_hours = form.opening_hours.data.strip()
        shop.latitude = form.latitude.data
        shop.longitude = form.longitude.data
        if form.document.data and getattr(form.document.data, "filename", None):
            saved = save_uploaded_file(
                form.document.data, "shop_documents", prefix="doc", allow_pdf=True
            )
            if saved:
                shop.document_filename = saved
        log_activity(current_user.id, "edit_shop", "Shop", shop.id, f"Edited {shop.name}")
        db.session.commit()
        flash("Shop details updated.", "success")
        return redirect(url_for("shop.shop_details", shop_id=shop.id))

    return render_template("shops/edit_shop.html", form=form, shop=shop)


@shop_bp.route("/<int:shop_id>/products")
def shop_products(shop_id: int):
    shop = db.get_or_404(Shop, shop_id)
    search = request.args.get("q", "")
    freshness_filter = request.args.get("freshness", "")
    inventory = get_shop_inventory(
        shop.id, search=search, freshness_filter=freshness_filter or None
    )
    return render_template(
        "shops/shop_products.html",
        shop=shop,
        inventory=inventory,
        search=search,
        freshness_filter=freshness_filter,
        can_manage=can_manage_shop(current_user, shop),
    )



@shop_bp.route("/api/list")
def api_shop_list():
    shops = list_shops(
        query=request.args.get("q", ""),
        neighborhood=request.args.get("neighborhood", ""),
        shop_type=request.args.get("shop_type", ""),
    )
    return jsonify(
        {
            "count": len(shops),
            "shops": [
                {
                    "id": s.id,
                    "name": s.name,
                    "neighborhood": s.neighborhood,
                    "city": s.city,
                    "shop_type": s.shop_type,
                }
                for s in shops
            ],
        }
    )


@shop_bp.route("/<int:shop_id>/api/inventory")
def api_shop_inventory(shop_id: int):
    shop = db.get_or_404(Shop, shop_id)
    if shop.verification_status != "approved" and not can_manage_shop(current_user, shop):
        abort(403)
    inv = get_shop_inventory(shop.id, search=request.args.get("q", ""))
    return jsonify(
        {
            "shop_id": shop.id,
            "shop_name": shop.name,
            "count": len(inv),
            "items": [
                {
                    "variant_id": row["variant"].id,
                    "variant_name": row["variant"].variant_name,
                    "price": row["listing"].current_price,
                    "currency": row["listing"].currency,
                    "freshness": row["freshness"]["tier"],
                }
                for row in inv
            ],
        }
    )



@shop_bp.route("/api/neighborhoods")
def api_shop_neighborhoods():
    counts = get_shop_neighborhood_counts()
    return jsonify({"neighborhoods": counts, "total_areas": len(counts)})
