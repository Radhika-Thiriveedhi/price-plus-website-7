"""Database constraint, mixin inheritance, and model property tests."""
import pytest
from sqlalchemy.exc import IntegrityError

from app.models.mixins import ReportLinkMixin, ShopVariantMixin, VariantLinkMixin
from app.models.price_history import PriceHistory
from app.models.price_report import PriceReport
from app.models.price_vote import PriceVote
from app.models.shop_product import ShopProduct
from app.models.watchlist import Watchlist
from extensions import db


def test_model_mixin_inheritance_and_constraints(sample_world):
    assert issubclass(ShopProduct, ShopVariantMixin)
    assert issubclass(PriceReport, ShopVariantMixin)
    assert issubclass(PriceHistory, ShopVariantMixin)
    assert issubclass(Watchlist, VariantLinkMixin)
    assert issubclass(PriceVote, ReportLinkMixin)

    dup_a = ShopProduct(shop_id=sample_world["shop_a"].id, variant_id=sample_world["var_1kg"].id, current_price=50.0)
    dup_b = ShopProduct(shop_id=sample_world["shop_a"].id, variant_id=sample_world["var_1kg"].id, current_price=55.0)
    db.session.add_all([dup_a, dup_b])
    with pytest.raises(IntegrityError):
        db.session.commit()
    db.session.rollback()


def test_shop_and_variant_computed_properties(sample_world):
    shop_a = sample_world["shop_a"]
    assert shop_a.is_approved is True
    assert shop_a.neighborhood in shop_a.full_address
    v1 = sample_world["var_1kg"]
    assert v1.unit_price(80.0) == 80.0
    assert "Royal Harvest" in v1.full_label
