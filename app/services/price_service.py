from extensions import db
from app.models.product_variant import ProductVariant
from app.models.shop import Shop
from app.models.shop_product import ShopProduct
from app.services.notification_service import log_activity, notify_watchlist_subscribers
from app.services.price_history_service import record_price_history
from app.utils.date_helpers import get_price_freshness, summarize_freshness_tiers, utcnow
from app.utils.validators import validate_positive_price


def upsert_shop_price(
    shop_id: int,
    variant_id: int,
    price: float,
    updated_by_id: int,
    in_stock: bool = True,
    price_source: str = "shop_owner",
    verification_status: str = "verified",
    note: str = None,
    currency: str = "INR",
    last_updated_at=None,
) -> ShopProduct:
    """Create or update a shop's verified listing price and persist PriceHistory."""
    clean_price = validate_positive_price(price)
    shop = db.session.get(Shop, shop_id)
    variant = db.session.get(ProductVariant, variant_id)
    if not shop or not variant:
        raise ValueError("Invalid shop or product variant selected.")

    existing = ShopProduct.query.filter_by(shop_id=shop_id, variant_id=variant_id).first()
    timestamp = last_updated_at or utcnow()
    prev_price = existing.current_price if existing else None

    if existing:
        existing.current_price = clean_price
        existing.currency = currency
        existing.in_stock = bool(in_stock)
        existing.price_source = price_source
        existing.verification_status = verification_status
        existing.last_updated_at = timestamp
        existing.updated_by_id = updated_by_id
        existing.notes = (note or "").strip() or existing.notes
        existing.is_active = True
        listing = existing
    else:
        listing = ShopProduct(
            shop_id=shop_id,
            variant_id=variant_id,
            current_price=clean_price,
            currency=currency,
            in_stock=bool(in_stock),
            price_source=price_source,
            verification_status=verification_status,
            last_updated_at=timestamp,
            updated_by_id=updated_by_id,
            notes=(note or "").strip() or None,
            is_active=True,
        )
        db.session.add(listing)
        db.session.flush()

    if prev_price is None or abs(clean_price - prev_price) >= 0.005:
        record_price_history(
            shop_id=shop_id,
            variant_id=variant_id,
            new_price=clean_price,
            previous_price=prev_price,
            source=price_source,
            recorded_by_id=updated_by_id,
            note=note or f"Updated by {price_source.replace('_', ' ')}",
            currency=currency,
            recorded_at=timestamp,
        )

    if verification_status == "verified" and in_stock and (
        prev_price is None or clean_price < prev_price
    ):
        notify_watchlist_subscribers(
            variant_id=variant_id,
            new_price=clean_price,
            shop_name=shop.name,
            currency=currency,
            variant_label=variant.full_label,
            link_url=f"/compare/{variant_id}",
        )

    log_activity(
        updated_by_id,
        "update_shop_price" if prev_price is not None else "add_shop_price",
        "ShopProduct",
        listing.id,
        f"{shop.name}: {variant.full_label} set to {clean_price} ({price_source})",
    )
    db.session.commit()
    return listing


def get_shop_inventory(shop_id: int, search: str = None, freshness_filter: str = None):
    q = (
        ShopProduct.query.join(ProductVariant, ProductVariant.id == ShopProduct.variant_id)
        .filter(ShopProduct.shop_id == shop_id, ShopProduct.is_active.is_(True))
        .order_by(ShopProduct.last_updated_at.desc())
    )
    items = q.all()
    rows = []
    needle = (search or "").strip().lower()
    for sp in items:
        product = sp.variant.product if sp.variant else None
        if needle:
            haystack = f"{product.name if product else ''} {product.brand if product else ''} {sp.variant.variant_name}".lower()
            if needle not in haystack:
                continue
        fresh = get_price_freshness(sp.last_updated_at)
        if freshness_filter and fresh["tier"] != freshness_filter:
            continue
        rows.append(
            {
                "listing": sp,
                "variant": sp.variant,
                "product": product,
                "freshness": fresh,
                "unit_price": sp.unit_price,
            }
        )
    return rows


def get_verified_active_listings(variant_id: int) -> list:
    """Return active, in-stock, verified ShopProduct listings at approved active shops."""
    return (
        ShopProduct.query.join(Shop, Shop.id == ShopProduct.shop_id)
        .filter(
            ShopProduct.variant_id == variant_id,
            ShopProduct.is_active.is_(True),
            ShopProduct.in_stock.is_(True),
            ShopProduct.verification_status == "verified",
            Shop.is_active.is_(True),
            Shop.verification_status == "approved",
        )
        .all()
    )



def archive_shop_listing(listing_id: int, actor_user_id: int) -> bool:
    """Soft-archive an existing shop price listing and log moderation activity."""
    listing = db.session.get(ShopProduct, listing_id)
    if not listing or not listing.is_active:
        return False
    listing.is_active = False
    log_activity(
        actor_user_id,
        "archive_shop_price",
        "ShopProduct",
        listing.id,
        f"Archived listing #{listing.id}",
    )
    db.session.commit()
    return True



def summarize_shop_freshness(shop_id: int) -> dict:
    """Summarize freshness tiers across active listings of a shop."""
    rows = ShopProduct.query.filter_by(shop_id=shop_id, is_active=True).all()
    return summarize_freshness_tiers([sp.last_updated_at for sp in rows])
