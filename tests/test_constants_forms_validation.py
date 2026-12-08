"""Validation and domain constant contract tests."""
from app.forms.price_forms import ShopPriceForm
from app.forms.price_report_forms import PriceReportForm
from app.utils.constants import (
    ALL_ROLES,
    CATEGORY_ICON_CHOICES,
    PACKAGING_CHOICES,
    SHOP_TYPE_CHOICES,
    UNIT_CHOICES,
)


def test_constants_and_form_validators(app):
    assert set(ALL_ROLES) == {"customer", "shop_owner", "admin"}
    assert len(UNIT_CHOICES) >= 6
    assert len(PACKAGING_CHOICES) >= 6
    assert len(SHOP_TYPE_CHOICES) >= 5
    assert len(CATEGORY_ICON_CHOICES) >= 5

    with app.test_request_context():
        pform = ShopPriceForm(shop_id=1, variant_id=1, current_price=-2.0)
        pform.shop_id.choices = [(1, "Test Shop")]
        pform.variant_id.choices = [(1, "Test Variant")]
        assert pform.validate() is False
        rform = PriceReportForm(shop_id=1, variant_id=1, reported_price=0.0)
        rform.shop_id.choices = [(1, "Test Shop")]
        rform.variant_id.choices = [(1, "Test Variant")]
        assert rform.validate() is False


def test_product_form_quantity_boundaries(app):
    from app.forms.product_forms import ProductVariantForm

    with app.test_request_context():
        vform = ProductVariantForm(variant_name="X", quantity_value=-5.0, unit="kg", packaging_type="Pouch")
        assert vform.validate() is False
