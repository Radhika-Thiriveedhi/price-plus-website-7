import csv
import os
from collections import Counter

from extensions import db
from app.models.category import Category
from app.models.price_history import PriceHistory
from app.models.price_report import PriceReport
from app.models.product import Product
from app.models.product_variant import ProductVariant
from app.models.shop import Shop
from app.models.shop_product import ShopProduct
from app.models.user import User
from app.services.comparison_service import get_variant_comparison
from app.utils.date_helpers import get_price_freshness
from app.utils.validators import sanitize_csv_cell


def get_platform_overview_metrics() -> dict:
    total_users = User.query.count()
    total_shops = Shop.query.filter_by(is_active=True, verification_status="approved").count()
    pending_shops = Shop.query.filter_by(verification_status="pending").count()
    total_products = Product.query.filter_by(is_active=True).count()
    total_variants = ProductVariant.query.filter_by(is_active=True).count()
    total_listings = ShopProduct.query.filter_by(is_active=True).count()
    pending_reports = PriceReport.query.filter(
        PriceReport.status.in_(["pending", "confirmed", "flagged"])
    ).count()
    approved_reports = PriceReport.query.filter_by(status="approved").count()
    total_history = PriceHistory.query.count()

    # Freshness breakdown across verified listings
    freshness_counts = Counter({"recent": 0, "needs_confirmation": 0, "stale": 0})
    for sp in ShopProduct.query.filter_by(is_active=True).all():
        f = get_price_freshness(sp.last_updated_at)
        freshness_counts[f["tier"]] += 1

    return {
        "total_users": total_users,
        "total_shops": total_shops,
        "pending_shops": pending_shops,
        "total_products": total_products,
        "total_variants": total_variants,
        "total_listings": total_listings,
        "pending_reports": pending_reports,
        "approved_reports": approved_reports,
        "total_history": total_history,
        "freshness_counts": dict(freshness_counts),
    }


def get_price_analysis_data() -> list:
    """Spread and savings breakdown across variants with multiple eligible shops."""
    rows = []
    for variant in ProductVariant.query.filter_by(is_active=True).all():
        comp = get_variant_comparison(variant.id)
        if not comp or not comp["eligible_rows"]:
            continue
        rows.append(
            {
                "variant": variant,
                "product": variant.product,
                "category": variant.product.category.name if variant.product and variant.product.category else "General",
                "shop_count": len(comp["eligible_rows"]),
                "lowest": comp["lowest_row"]["price"],
                "highest": comp["highest_row"]["price"],
                "average": comp["average_price"],
                "spread": comp["max_savings"],
                "spread_pct": comp["savings_percent"],
                "lowest_shop": comp["lowest_row"]["shop"].name,
                "currency": comp["lowest_row"]["currency"],
            }
        )
    rows.sort(key=lambda r: (-r["spread_pct"], -r["spread"]))
    return rows


def get_shop_performance_data() -> list:
    """Scorecard for each approved shop: freshness, competitiveness, and report count."""
    shops = Shop.query.filter_by(is_active=True, verification_status="approved").all()
    all_variants = ProductVariant.query.filter_by(is_active=True).all()
    lowest_map = {}
    for v in all_variants:
        comp = get_variant_comparison(v.id)
        if comp and comp["lowest_row"]:
            lowest_map[v.id] = comp["lowest_row"]["price"]

    results = []
    for shop in shops:
        listings = shop.shop_products.filter_by(is_active=True).all()
        recent = 0
        stale = 0
        cheapest_wins = 0
        for sp in listings:
            fresh = get_price_freshness(sp.last_updated_at)
            if fresh["tier"] == "recent":
                recent += 1
            elif fresh["tier"] == "stale":
                stale += 1
            low_p = lowest_map.get(sp.variant_id)
            if low_p is not None and abs(sp.current_price - low_p) < 0.005 and not fresh["is_stale"]:
                cheapest_wins += 1

        reports_count = shop.price_reports.count()
        freshness_score = round((recent / len(listings)) * 100) if listings else 0
        results.append(
            {
                "shop": shop,
                "listing_count": len(listings),
                "recent_count": recent,
                "stale_count": stale,
                "cheapest_wins": cheapest_wins,
                "reports_count": reports_count,
                "freshness_score": freshness_score,
            }
        )
    results.sort(key=lambda r: (-r["cheapest_wins"], -r["freshness_score"]))
    return results


def get_product_trends_data() -> list:
    """Recent price movements across products from PriceHistory."""
    trends = []
    for variant in ProductVariant.query.filter_by(is_active=True).all():
        records = (
            PriceHistory.query.filter_by(variant_id=variant.id)
            .order_by(PriceHistory.recorded_at.desc())
            .all()
        )
        if not records:
            continue
        latest = records[0]
        prices = [r.price for r in records]
        trends.append(
            {
                "variant": variant,
                "product": variant.product,
                "updates_count": len(records),
                "latest_price": latest.price,
                "latest_change": latest.price_change,
                "latest_change_pct": latest.change_percent,
                "latest_direction": latest.direction,
                "min_ever": min(prices),
                "max_ever": max(prices),
                "last_recorded_at": latest.recorded_at,
            }
        )
    trends.sort(key=lambda t: (-abs(t["latest_change_pct"]), -t["updates_count"]))
    return trends


def get_category_distribution() -> list:
    cats = Category.query.filter_by(is_active=True).order_by(Category.display_order.asc()).all()
    return [
        {
            "name": c.name,
            "product_count": c.products.filter_by(is_active=True).count(),
        }
        for c in cats
    ]


def export_shop_performance_csv(export_root: str):
    data = get_shop_performance_data()
    out_dir = os.path.join(export_root, "shop_reports")
    os.makedirs(out_dir, exist_ok=True)
    filename = "shop_performance_summary.csv"
    filepath = os.path.join(out_dir, filename)
    with open(filepath, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(
            [
                "Shop Name",
                "Neighborhood",
                "Active Listings",
                "Recent Prices",
                "Stale Prices",
                "Cheapest Wins",
                "Community Reports",
                "Freshness Score %",
            ]
        )
        for row in data:
            writer.writerow(
                [
                    sanitize_csv_cell(row["shop"].name),
                    sanitize_csv_cell(row["shop"].neighborhood),
                    row["listing_count"],
                    row["recent_count"],
                    row["stale_count"],
                    row["cheapest_wins"],
                    row["reports_count"],
                    f"{row['freshness_score']}%",
                ]
            )
    return filepath, filename
