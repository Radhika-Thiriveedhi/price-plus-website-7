from sqlalchemy import or_

from extensions import db
from app.models.shop import Shop
from app.models.shop_member import ShopMember
from app.services.notification_service import create_notification, log_activity
from app.utils.location_helpers import slugify, sort_shops_by_distance
from app.utils.validators import sanitize_search_query, save_uploaded_file


def _unique_shop_slug(name: str) -> str:
    base = slugify(name)
    candidate = base
    idx = 2
    while Shop.query.filter_by(slug=candidate).first() is not None:
        candidate = f"{base}-{idx}"
        idx += 1
    return candidate


def create_shop(
    data: dict,
    owner_id: int,
    document_file=None,
    auto_approve: bool = False,
) -> Shop:
    doc_name = (
        save_uploaded_file(document_file, "shop_documents", prefix="doc", allow_pdf=True)
        if document_file
        else None
    )
    shop = Shop(
        name=data["name"].strip(),
        slug=_unique_shop_slug(data["name"]),
        owner_id=owner_id,
        shop_type=data.get("shop_type") or "Kirana & Groceries",
        description=(data.get("description") or "").strip() or None,
        address_line=data["address_line"].strip(),
        neighborhood=data["neighborhood"].strip(),
        city=(data.get("city") or "Bengaluru").strip(),
        pincode=data["pincode"].strip(),
        phone=data["phone"].strip(),
        email=(data.get("email") or "").strip() or None,
        opening_hours=(data.get("opening_hours") or "7:30 AM – 9:30 PM").strip(),
        latitude=float(data["latitude"]) if data.get("latitude") else None,
        longitude=float(data["longitude"]) if data.get("longitude") else None,
        document_filename=doc_name,
        verification_status="approved" if auto_approve else "pending",
        is_active=True,
    )
    db.session.add(shop)
    db.session.flush()

    member = ShopMember(
        shop_id=shop.id,
        user_id=owner_id,
        member_role="owner",
        can_update_prices=True,
        can_manage_products=True,
    )
    db.session.add(member)
    log_activity(
        owner_id,
        "register_shop",
        "Shop",
        shop.id,
        f"Registered shop {shop.name} in {shop.neighborhood} ({shop.verification_status})",
    )
    db.session.commit()
    return shop


def list_shops(
    query: str = None,
    neighborhood: str = None,
    shop_type: str = None,
    include_unapproved: bool = False,
):
    q = Shop.query
    if not include_unapproved:
        q = q.filter(Shop.is_active.is_(True), Shop.verification_status == "approved")

    clean_q = sanitize_search_query(query)
    if clean_q:
        term = f"%{clean_q}%"
        q = q.filter(
            or_(
                Shop.name.ilike(term),
                Shop.neighborhood.ilike(term),
                Shop.city.ilike(term),
                Shop.pincode.ilike(term),
                Shop.address_line.ilike(term),
            )
        )
    if neighborhood:
        q = q.filter(Shop.neighborhood.ilike(f"%{neighborhood.strip()}%"))
    if shop_type:
        q = q.filter(Shop.shop_type == shop_type)
    return q.order_by(Shop.name.asc()).all()


def update_shop_verification(
    shop: Shop,
    status: str,
    admin_user_id: int,
    reason: str = None,
) -> Shop:
    shop.verification_status = status
    if status == "suspended":
        shop.is_active = False
    elif status == "approved":
        shop.is_active = True

    if shop.owner_id:
        note_text = (
            f"Your shop '{shop.name}' has been approved and is now live in local comparisons."
            if status == "approved"
            else f"Status for '{shop.name}' changed to {status}."
            + (f" Note: {reason}" if reason else "")
        )
        create_notification(
            user_id=shop.owner_id,
            title=f"Shop {status.title()}: {shop.name}",
            message=note_text,
            notification_type="shop_status",
            link_url=f"/shops/{shop.id}",
        )

    log_activity(
        admin_user_id,
        f"shop_{status}",
        "Shop",
        shop.id,
        f"Set shop {shop.name} status to {status}" + (f" ({reason})" if reason else ""),
    )
    db.session.commit()
    return shop



def find_shops_near_point(lat: float, lon: float, max_km: float = 5.0) -> list:
    """Return approved active shops within max_km sorted closest-first."""
    approved = Shop.query.filter_by(is_active=True, verification_status="approved").all()
    ranked = sort_shops_by_distance(approved, lat, lon)
    return [entry for entry in ranked if entry["distance_km"] <= float(max_km)]



def get_shop_directory_summary() -> dict:
    """Return status breakdown and unique covered neighborhoods across shops."""
    approved = Shop.query.filter_by(is_active=True, verification_status="approved").all()
    pending = Shop.query.filter_by(verification_status="pending").count()
    areas = sorted({s.neighborhood for s in approved if s.neighborhood})
    return {"approved_count": len(approved), "pending_count": pending, "neighborhoods": areas}



def get_shop_neighborhood_counts() -> dict:
    """Return sorted mapping of neighborhood -> active approved shop count."""
    approved = Shop.query.filter_by(is_active=True, verification_status="approved").all()
    counts: dict[str, int] = {}
    for s in approved:
        if s.neighborhood:
            counts[s.neighborhood] = counts.get(s.neighborhood, 0) + 1
    return dict(sorted(counts.items()))
