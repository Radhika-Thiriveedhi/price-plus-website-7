import csv
import os
from flask import current_app, has_app_context

from extensions import db
from app.models.price_report import PriceReport
from app.models.product import Product
from app.models.product_variant import ProductVariant
from app.models.shop import Shop
from app.models.shop_product import ShopProduct
from app.services.price_service import get_verified_active_listings
from app.utils.currency import calculate_unit_price, format_currency
from app.utils.date_helpers import get_price_freshness
from app.utils.location_helpers import matches_area
from app.utils.validators import sanitize_csv_cell


def _exclude_stale_from_cheapest() -> bool:
    if has_app_context():
        return bool(current_app.config.get("STALE_EXCLUDED_FROM_CHEAPEST", True))
    return True


def get_variant_comparison(
    variant_id: int,
    area_filter: str = None,
    sort_by: str = "price_asc",
):
    """
    Compare an exact product variant across approved local shops.

    Rules enforced:
      - Compares strictly the same product, brand, quantity, and packaging variant.
      - Separates community reports from verified shop prices.
      - Excludes rejected, expired, out-of-stock, and stale listings from cheapest-price ranking.
    """
    variant = db.session.get(ProductVariant, variant_id)
    if not variant:
        return None

    listings = (
        ShopProduct.query.join(Shop, Shop.id == ShopProduct.shop_id)
        .filter(
            ShopProduct.variant_id == variant.id,
            Shop.is_active.is_(True),
            Shop.verification_status == "approved",
        )
        .all()
    )

    exclude_stale = _exclude_stale_from_cheapest()
    eligible_rows = []
    excluded_rows = []

    for sp in listings:
        if area_filter and not matches_area(sp.shop, area_filter):
            continue
        freshness = get_price_freshness(sp.last_updated_at)
        unit_info = calculate_unit_price(
            sp.current_price,
            variant.normalized_base_qty,
            variant.base_unit,
            sp.currency,
        )

        exclusion_reason = None
        if not sp.is_active:
            exclusion_reason = "Inactive listing"
        elif sp.verification_status in {"rejected", "expired", "pending"}:
            exclusion_reason = f"{sp.verification_status.title()} listing"
        elif not sp.in_stock:
            exclusion_reason = "Out of stock"
        elif exclude_stale and freshness["is_stale"]:
            exclusion_reason = f"Stale ({freshness['age_label']})"

        row = {
            "listing": sp,
            "shop": sp.shop,
            "price": sp.current_price,
            "currency": sp.currency,
            "formatted_price": format_currency(sp.current_price, sp.currency),
            "unit_price": unit_info["unit_price"],
            "unit_price_formatted": unit_info["formatted"],
            "freshness": freshness,
            "source_label": sp.source_label,
            "verification_status": sp.verification_status,
            "exclusion_reason": exclusion_reason,
            "diff_from_lowest": 0.0,
            "diff_percent": 0.0,
            "is_lowest": False,
        }

        if exclusion_reason:
            excluded_rows.append(row)
        else:
            eligible_rows.append(row)

    # Sort eligible rows
    if sort_by == "price_desc":
        eligible_rows.sort(key=lambda r: (-r["price"], r["freshness"]["age_days"]))
    elif sort_by == "freshness":
        eligible_rows.sort(key=lambda r: (r["freshness"]["age_days"], r["price"]))
    elif sort_by == "shop_name":
        eligible_rows.sort(key=lambda r: r["shop"].name.lower())
    else:  # price_asc default
        eligible_rows.sort(key=lambda r: (r["price"], r["freshness"]["age_days"]))

    lowest_row = min(eligible_rows, key=lambda r: r["price"]) if eligible_rows else None
    highest_row = max(eligible_rows, key=lambda r: r["price"]) if eligible_rows else None
    avg_price = (
        round(sum(r["price"] for r in eligible_rows) / len(eligible_rows), 2)
        if eligible_rows
        else None
    )

    if lowest_row:
        min_p = lowest_row["price"]
        for r in eligible_rows:
            delta = round(r["price"] - min_p, 2)
            r["diff_from_lowest"] = delta
            r["diff_percent"] = round((delta / min_p) * 100.0, 1) if min_p > 0 else 0.0
            r["is_lowest"] = abs(delta) < 0.005

    max_savings = (
        round(highest_row["price"] - lowest_row["price"], 2)
        if lowest_row and highest_row and highest_row["price"] > lowest_row["price"]
        else 0.0
    )
    savings_percent = (
        round((max_savings / highest_row["price"]) * 100.0, 1)
        if max_savings > 0 and highest_row and highest_row["price"] > 0
        else 0.0
    )

    # Community reports stored separately (Rule C)
    reports_q = (
        PriceReport.query.join(Shop, Shop.id == PriceReport.shop_id)
        .filter(
            PriceReport.variant_id == variant.id,
            PriceReport.status.in_(["pending", "confirmed", "flagged"]),
            Shop.is_active.is_(True),
        )
        .order_by(PriceReport.observed_date.desc(), PriceReport.created_at.desc())
    )
    community_reports = []
    for rep in reports_q.all():
        if area_filter and not matches_area(rep.shop, area_filter):
            continue
        community_reports.append(
            {
                "report": rep,
                "shop": rep.shop,
                "freshness": get_price_freshness(rep.observed_date),
                "formatted_price": format_currency(rep.reported_price, rep.currency),
            }
        )

    # Other variants of the same product for unit-value context
    other_variants = []
    if variant.product:
        for ov in variant.product.active_variants:
            if ov.id == variant.id:
                continue
            ov_listings = get_verified_active_listings(ov.id)
            ov_eligible = [
                sp for sp in ov_listings if not get_price_freshness(sp.last_updated_at)["is_stale"]
            ]
            ov_min = min(ov_eligible, key=lambda x: x.current_price) if ov_eligible else None
            other_variants.append(
                {
                    "variant": ov,
                    "lowest": ov_min,
                    "unit_info": calculate_unit_price(
                        ov_min.current_price, ov.normalized_base_qty, ov.base_unit, ov_min.currency
                    )
                    if ov_min
                    else None,
                }
            )

    return {
        "variant": variant,
        "product": variant.product,
        "eligible_rows": eligible_rows,
        "excluded_rows": excluded_rows,
        "community_reports": community_reports,
        "lowest_row": lowest_row,
        "highest_row": highest_row,
        "average_price": avg_price,
        "max_savings": max_savings,
        "savings_percent": savings_percent,
        "other_variants": other_variants,
    }


def get_cheapest_deals(
    category_id: int = None,
    area: str = None,
    query: str = None,
    limit: int = 24,
):
    """Aggregate lowest eligible verified prices across exact product variants."""
    vq = ProductVariant.query.join(Product, Product.id == ProductVariant.product_id).filter(
        ProductVariant.is_active.is_(True), Product.is_active.is_(True)
    )
    if category_id:
        vq = vq.filter(Product.category_id == int(category_id))
    if query:
        term = f"%{query.strip()}%"
        vq = vq.filter(
            db.or_(
                Product.name.ilike(term),
                Product.brand.ilike(term),
                ProductVariant.variant_name.ilike(term),
            )
        )

    deals = []
    for variant in vq.order_by(Product.name.asc()).all():
        comp = get_variant_comparison(variant.id, area_filter=area)
        if not comp or not comp["eligible_rows"]:
            continue
        lowest = comp["lowest_row"]
        deals.append(
            {
                "variant": variant,
                "product": variant.product,
                "lowest": lowest,
                "highest": comp["highest_row"],
                "shop_count": len(comp["eligible_rows"]),
                "max_savings": comp["max_savings"],
                "savings_percent": comp["savings_percent"],
                "pending_reports_count": len(comp["community_reports"]),
            }
        )

    deals.sort(key=lambda d: (-d["max_savings"], d["lowest"]["price"]))
    return deals[:limit] if limit else deals


def export_comparison_csv(variant_id: int, export_root: str):
    comp = get_variant_comparison(variant_id)
    if not comp:
        return None
    out_dir = os.path.join(export_root, "price_comparisons")
    os.makedirs(out_dir, exist_ok=True)
    filename = f"comparison_variant_{variant_id}.csv"
    filepath = os.path.join(out_dir, filename)

    with open(filepath, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(
            [
                "Shop",
                "Neighborhood",
                "Product",
                "Exact Variant",
                "Price",
                "Unit Price",
                "Diff from Lowest",
                "Freshness Status",
                "Last Updated",
                "Source",
                "Verification",
            ]
        )
        for row in comp["eligible_rows"]:
            writer.writerow(
                [
                    sanitize_csv_cell(c)
                    for c in (
                        row["shop"].name,
                        row["shop"].neighborhood,
                        comp["product"].display_title,
                        comp["variant"].variant_name,
                        row["formatted_price"],
                        row["unit_price_formatted"],
                        "Lowest" if row["is_lowest"] else f"+{row['diff_from_lowest']:.2f}",
                        row["freshness"]["status"],
                        row["freshness"]["formatted_date"],
                        row["source_label"],
                        row["verification_status"],
                    )
                ]
            )
    return filepath, filename


def compute_spread_summary(eligible_rows: list) -> dict:
    """Compute lowest, highest, average, and spread percentage from eligible comparison rows."""
    if not eligible_rows:
        return {"lowest_row": None, "highest_row": None, "average_price": None, "max_savings": 0.0, "savings_percent": 0.0}
    lowest = min(eligible_rows, key=lambda r: r["price"])
    highest = max(eligible_rows, key=lambda r: r["price"])
    avg_p = round(sum(r["price"] for r in eligible_rows) / len(eligible_rows), 2)
    spread = round(highest["price"] - lowest["price"], 2) if highest["price"] > lowest["price"] else 0.0
    pct = round((spread / highest["price"]) * 100.0, 1) if spread > 0 and highest["price"] > 0 else 0.0
    return {
        "lowest_row": lowest,
        "highest_row": highest,
        "average_price": avg_p,
        "max_savings": spread,
        "savings_percent": pct,
    }
