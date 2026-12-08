"""Shared query, form-extraction, and view-model helpers for Flask routes."""
from flask import request


def get_approved_shops():
    from app.models.shop import Shop

    return (
        Shop.query.filter_by(is_active=True, verification_status="approved")
        .order_by(Shop.name.asc())
        .all()
    )


def get_active_variants():
    from app.models.product import Product
    from app.models.product_variant import ProductVariant

    return (
        ProductVariant.query.join(Product, Product.id == ProductVariant.product_id)
        .filter(ProductVariant.is_active.is_(True), Product.is_active.is_(True))
        .order_by(Product.name.asc(), ProductVariant.normalized_base_qty.asc())
        .all()
    )


def build_product_cards(products):
    from app.services.product_service import get_product_variant_summaries

    return [{"product": p, "variants": get_product_variant_summaries(p)} for p in products]


def annotate_price_reports(reports):
    from app.utils.date_helpers import get_price_freshness

    return [{"report": r, "freshness": get_price_freshness(r.observed_date)} for r in reports]


def query_filtered_price_reports(status: str = "", limit: int = None):
    from app.models.price_report import PriceReport

    q = PriceReport.query.order_by(PriceReport.created_at.desc())
    if status:
        q = q.filter(PriceReport.status == status)
    if limit:
        q = q.limit(limit)
    return annotate_price_reports(q.all())


def extract_shop_form_data(form, include_geo: bool = False) -> dict:
    payload = {
        "name": form.shop_name.data if hasattr(form, "shop_name") else form.name.data,
        "shop_type": form.shop_type.data,
        "address_line": form.address_line.data,
        "neighborhood": form.neighborhood.data,
        "city": form.city.data,
        "pincode": form.pincode.data,
        "phone": form.phone.data,
        "email": form.email.data,
        "opening_hours": form.opening_hours.data,
    }
    if include_geo:
        payload["description"] = getattr(form, "description", None).data if hasattr(form, "description") else None
        payload["latitude"] = getattr(form, "latitude", None).data if hasattr(form, "latitude") else None
        payload["longitude"] = getattr(form, "longitude", None).data if hasattr(form, "longitude") else None
    return payload


def prefill_shop_variant_select(form) -> None:
    if request.method != "GET":
        return
    if hasattr(form, "shop_id") and request.args.get("shop_id", type=int):
        form.shop_id.data = request.args.get("shop_id", type=int)
    if hasattr(form, "variant_id") and request.args.get("variant_id", type=int):
        form.variant_id.data = request.args.get("variant_id", type=int)
