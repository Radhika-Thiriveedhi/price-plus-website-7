from extensions import db
from app.models.product_variant import ProductVariant
from app.models.watchlist import Watchlist
from app.services.comparison_service import get_variant_comparison
from app.utils.currency import format_currency


def add_or_update_watchlist(
    user_id: int,
    variant_id: int,
    target_price: float = None,
    notify_on_drop: bool = True,
    notes: str = None,
) -> Watchlist:
    variant = db.session.get(ProductVariant, variant_id)
    if not variant:
        raise ValueError("Product variant not found.")

    item = Watchlist.query.filter_by(user_id=user_id, variant_id=variant_id).first()
    clean_target = float(target_price) if target_price is not None and target_price != "" else None
    if item:
        item.target_price = clean_target
        item.notify_on_drop = bool(notify_on_drop)
        if notes is not None:
            item.notes = notes.strip()[:200] or None
    else:
        item = Watchlist(
            user_id=user_id,
            variant_id=variant_id,
            target_price=clean_target,
            notify_on_drop=bool(notify_on_drop),
            notes=(notes or "").strip()[:200] or None,
        )
        db.session.add(item)
    db.session.commit()
    return item


def remove_from_watchlist(user_id: int, watchlist_id: int) -> bool:
    item = Watchlist.query.filter_by(id=watchlist_id, user_id=user_id).first()
    if not item:
        return False
    db.session.delete(item)
    db.session.commit()
    return True


def get_user_watchlist_with_prices(user_id: int) -> list:
    items = (
        Watchlist.query.filter_by(user_id=user_id)
        .order_by(Watchlist.created_at.desc())
        .all()
    )
    enriched = []
    for item in items:
        comp = get_variant_comparison(item.variant_id)
        lowest = comp["lowest_row"] if comp else None
        below_target = False
        if lowest and item.target_price is not None:
            below_target = lowest["price"] <= item.target_price
        enriched.append(
            {
                "watchlist": item,
                "variant": item.variant,
                "product": item.variant.product if item.variant else None,
                "lowest": lowest,
                "shop_count": len(comp["eligible_rows"]) if comp else 0,
                "below_target": below_target,
                "target_formatted": (
                    format_currency(item.target_price) if item.target_price is not None else "Any drop"
                ),
            }
        )
    return enriched



def get_triggered_watchlist_alerts(user_id: int) -> list:
    """Return enriched watchlist entries currently below the customer's target price."""
    return [item for item in get_user_watchlist_with_prices(user_id) if item["below_target"]]



def count_active_price_alerts(user_id: int) -> int:
    """Count user watchlist items with drop alerts enabled."""
    return Watchlist.query.filter_by(user_id=user_id, notify_on_drop=True).count()
