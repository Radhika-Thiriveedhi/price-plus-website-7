from app.models.shop import Shop
from app.models.shop_member import ShopMember


def can_manage_shop(user, shop: Shop) -> bool:
    if not user or not user.is_authenticated or not shop:
        return False
    if user.is_admin:
        return True
    if shop.owner_id == user.id:
        return True
    membership = ShopMember.query.filter_by(
        shop_id=shop.id, user_id=user.id, is_active=True
    ).first()
    return membership is not None


def can_update_shop_price(user, shop: Shop) -> bool:
    if not user or not user.is_authenticated or not shop:
        return False
    if user.is_admin or shop.owner_id == user.id:
        return True
    membership = ShopMember.query.filter_by(
        shop_id=shop.id, user_id=user.id, is_active=True
    ).first()
    return bool(membership and membership.can_update_prices)


def can_manage_shop_products(user, shop: Shop) -> bool:
    if not user or not user.is_authenticated or not shop:
        return False
    if user.is_admin or shop.owner_id == user.id:
        return True
    membership = ShopMember.query.filter_by(
        shop_id=shop.id, user_id=user.id, is_active=True
    ).first()
    return bool(membership and membership.can_manage_products)


def get_user_managed_shops(user):
    if not user or not user.is_authenticated:
        return []
    if user.is_admin:
        return Shop.query.order_by(Shop.name.asc()).all()
    owned_ids = {s.id for s in Shop.query.filter_by(owner_id=user.id).all()}
    member_ids = {
        m.shop_id
        for m in ShopMember.query.filter_by(user_id=user.id, is_active=True).all()
    }
    all_ids = owned_ids | member_ids
    if not all_ids:
        return []
    return Shop.query.filter(Shop.id.in_(all_ids)).order_by(Shop.name.asc()).all()
