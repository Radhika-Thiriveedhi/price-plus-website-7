from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user

from extensions import db
from app.forms.shop_forms import ShopForm
from app.models.price_report import PriceReport
from app.models.shop import Shop
from app.services.notification_service import log_activity
from app.services.price_service import get_shop_inventory
from app.services.shop_service import create_shop, list_shops
from app.utils.constants import SHOP_TYPE_CHOICES
from app.utils.date_helpers import get_price_freshness
from app.utils.decorators import shop_owner_required
from app.utils.permissions import can_manage_shop
from app.utils.validators import save_uploaded_file

shop_bp = Blueprint("shop", __name__, url_prefix="/shops")


@shop_bp.route("/")
def shop_list():
    query = request.args.get("q", "")
    neighborhood = request.args.get("neighborhood", "")
    shop_type = request.args.get("shop_type", "")
    shops = list_shops(query=query, neighborhood=neighborhood, shop_type=shop_type)

    neighborhoods = sorted(
        {
            s.neighborhood
            for s in Shop.query.filter_by(is_active=True, verification_status="approved").all()
            if s.neighborhood
        }
    )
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
            {
                "name": form.name.data,
                "shop_type": form.shop_type.data,
                "description": form.description.data,
                "address_line": form.address_line.data,
                "neighborhood": form.neighborhood.data,
                "city": form.city.data,
                "pincode": form.pincode.data,
                "phone": form.phone.data,
                "email": form.email.data,
                "opening_hours": form.opening_hours.data,
                "latitude": form.latitude.data,
                "longitude": form.longitude.data,
            },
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
    shop = Shop.query.get_or_404(shop_id)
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
    annotated_reports = [
        {"report": r, "freshness": get_price_freshness(r.observed_date)}
        for r in reports
    ]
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
    shop = Shop.query.get_or_404(shop_id)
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
    shop = Shop.query.get_or_404(shop_id)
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
