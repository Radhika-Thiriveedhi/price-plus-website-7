"""Unit tests for shop authorization helpers."""
from types import SimpleNamespace

from app.utils.permissions import (
    can_manage_shop,
    can_manage_shop_products,
    can_update_shop_price,
    get_user_managed_shops,
)


def test_anonymous_and_unrelated_customer_denied(sample_world):
    anon = SimpleNamespace(is_authenticated=False)
    shop_a = sample_world["shop_a"]
    assert can_manage_shop(anon, shop_a) is False
    assert can_update_shop_price(None, shop_a) is False
    assert get_user_managed_shops(anon) == []

    cust = sample_world["cust1"]
    assert can_manage_shop(cust, shop_a) is False
    assert can_update_shop_price(cust, shop_a) is False
    assert can_manage_shop_products(cust, shop_a) is False


def test_owner_and_admin_managed_shops_resolution(sample_world):
    owner = sample_world["owner"]
    admin = sample_world["admin"]
    shop_a = sample_world["shop_a"]
    assert can_manage_shop(owner, shop_a) is True
    assert can_manage_shop(admin, shop_a) is True
    owner_shops = get_user_managed_shops(owner)
    assert any(s.id == shop_a.id for s in owner_shops)
    assert len(get_user_managed_shops(admin)) >= 3
