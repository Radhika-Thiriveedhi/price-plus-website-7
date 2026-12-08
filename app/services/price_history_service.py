import csv
import os
from datetime import timedelta

from extensions import db
from app.models.price_history import PriceHistory
from app.models.product_variant import ProductVariant
from app.utils.currency import format_currency
from app.utils.date_helpers import utcnow
from app.utils.validators import sanitize_csv_cell


def record_price_history(
    shop_id: int,
    variant_id: int,
    new_price: float,
    previous_price: float = None,
    source: str = "shop_owner",
    recorded_by_id: int = None,
    note: str = None,
    currency: str = "INR",
    recorded_at=None,
) -> PriceHistory:
    price_val = round(float(new_price), 2)
    prev_val = round(float(previous_price), 2) if previous_price is not None else None
    delta = round(price_val - prev_val, 2) if prev_val is not None else 0.0
    pct = round((delta / prev_val) * 100.0, 2) if prev_val and prev_val > 0 else 0.0

    entry = PriceHistory(
        shop_id=shop_id,
        variant_id=variant_id,
        price=price_val,
        previous_price=prev_val,
        price_change=delta,
        change_percent=pct,
        currency=currency,
        source=source,
        recorded_by_id=recorded_by_id,
        note=(note or "")[:255] or None,
        recorded_at=recorded_at or utcnow(),
    )
    db.session.add(entry)
    return entry


def get_variant_price_history(variant_id: int, shop_id: int = None, days: int = 90) -> dict:
    """Return chronological price records and chart series for an exact variant."""
    variant = db.session.get(ProductVariant, variant_id)
    if not variant:
        return None

    q = PriceHistory.query.filter_by(variant_id=variant_id)
    if shop_id:
        q = q.filter_by(shop_id=shop_id)
    if days and days > 0:
        cutoff = utcnow() - timedelta(days=days)
        q = q.filter(PriceHistory.recorded_at >= cutoff)

    records = q.order_by(PriceHistory.recorded_at.asc()).all()
    prices = [r.price for r in records]
    min_price = min(prices) if prices else None
    max_price = max(prices) if prices else None
    avg_price = round(sum(prices) / len(prices), 2) if prices else None

    # Build per-shop series for SVG/Canvas multi-line trend chart
    shops_map = {}
    for r in records:
        shop_name = r.shop.name if r.shop else f"Shop #{r.shop_id}"
        if r.shop_id not in shops_map:
            shops_map[r.shop_id] = {
                "shop_id": r.shop_id,
                "shop_name": shop_name,
                "points": [],
            }
        shops_map[r.shop_id]["points"].append(
            {
                "date": r.recorded_at.strftime("%Y-%m-%d"),
                "label": r.recorded_at.strftime("%d %b"),
                "price": r.price,
                "source": r.source,
                "change": r.price_change,
            }
        )

    latest_change = records[-1] if records else None
    return {
        "variant": variant,
        "records": list(reversed(records)),
        "chronological": records,
        "series": list(shops_map.values()),
        "stats": {
            "count": len(records),
            "min_price": min_price,
            "max_price": max_price,
            "avg_price": avg_price,
            "latest_change": latest_change.price_change if latest_change else 0.0,
            "latest_direction": latest_change.direction if latest_change else "initial",
        },
    }


def export_price_history_csv(variant_id: int, export_root: str):
    data = get_variant_price_history(variant_id, days=365)
    if not data:
        return None
    out_dir = os.path.join(export_root, "price_history")
    os.makedirs(out_dir, exist_ok=True)
    filename = f"price_history_variant_{variant_id}.csv"
    filepath = os.path.join(out_dir, filename)

    with open(filepath, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(
            [
                "Recorded Date",
                "Product",
                "Variant",
                "Shop",
                "Price",
                "Previous Price",
                "Change",
                "Change %",
                "Source",
                "Note",
            ]
        )
        for rec in data["records"]:
            writer.writerow(
                [
                    sanitize_csv_cell(c)
                    for c in (
                        rec.recorded_at.strftime("%Y-%m-%d %H:%M"),
                        data["variant"].product.display_title,
                        data["variant"].variant_name,
                        rec.shop.name if rec.shop else "",
                        format_currency(rec.price, rec.currency),
                        format_currency(rec.previous_price, rec.currency)
                        if rec.previous_price is not None
                        else "—",
                        f"{rec.price_change:+.2f}",
                        f"{rec.change_percent:+.1f}%",
                        rec.source,
                        rec.note or "",
                    )
                ]
            )
    return filepath, filename



def get_shop_price_volatility(variant_id: int) -> list:
    """Return min, max, and net movement span per shop for a variant."""
    data = get_variant_price_history(variant_id, days=365)
    if not data:
        return []
    summary = []
    for series in data["series"]:
        prices = [pt["price"] for pt in series["points"]]
        if not prices:
            continue
        summary.append(
            {
                "shop_id": series["shop_id"],
                "shop_name": series["shop_name"],
                "min_price": min(prices),
                "max_price": max(prices),
                "swing": round(max(prices) - min(prices), 2),
                "observations": len(prices),
            }
        )
    summary.sort(key=lambda item: (-item["swing"], item["shop_name"]))
    return summary



def get_recent_price_drops(days: int = 30, limit: int = 10) -> list:
    """Return recent negative price change entries ordered by biggest drop %."""
    cutoff = utcnow() - timedelta(days=max(1, int(days)))
    drops = (
        PriceHistory.query.filter(
            PriceHistory.recorded_at >= cutoff,
            PriceHistory.price_change < 0,
        )
        .order_by(PriceHistory.change_percent.asc(), PriceHistory.recorded_at.desc())
        .limit(max(1, int(limit)))
        .all()
    )
    return [
        {
            "shop": rec.shop.name if rec.shop else f"Shop #{rec.shop_id}",
            "variant": rec.variant.full_label if rec.variant else f"Variant #{rec.variant_id}",
            "price": rec.price,
            "previous_price": rec.previous_price,
            "price_change": rec.price_change,
            "change_percent": rec.change_percent,
        }
        for rec in drops
    ]
