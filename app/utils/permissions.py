from app.models.shop import Shop
from app.models.shop_member import ShopMember


def _active_membership(user_id: int, shop_id: int):
    return ShopMember.query.filter_by(
        shop_id=shop_id, user_id=user_id, is_active=True
    ).first()


def _has_shop_permission(user, shop, flag_attr: str = None) -> bool:
    if not user or not user.is_authenticated or not shop:
        return False
    if user.is_admin or shop.owner_id == user.id:
        return True
    membership = _active_membership(user.id, shop.id)
    if membership is None:
        return False
    return bool(getattr(membership, flag_attr, True)) if flag_attr else True


def can_manage_shop(user, shop) -> bool:
    return _has_shop_permission(user, shop)


def can_update_shop_price(user, shop) -> bool:
    return _has_shop_permission(user, shop, "can_update_prices")


def can_manage_shop_products(user, shop) -> bool:
    return _has_shop_permission(user, shop, "can_manage_products")


def get_user_managed_shops(user):
    if not user or not user.is_authenticated:
        return []
    if user.is_admin:
        return Shop.query.filter_by(is_active=True).order_by(Shop.name.asc()).all()
    owned_ids = {s.id for s in user.owned_shops.filter_by(is_active=True).all()}
    member_ids = {
        m.shop_id for m in ShopMember.query.filter_by(user_id=user.id, is_active=True).all()
    }
    all_ids = owned_ids | member_ids
    if not all_ids:
        return []
    return (
        Shop.query.filter(Shop.id.in_(all_ids), Shop.is_active.is_(True))
        .order_by(Shop.name.asc())
        .all()
    )
