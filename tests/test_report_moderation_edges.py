"""Edge-case tests for voting transitions and moderation flags."""
import pytest

from app.models.price_report import PriceReport
from app.models.shop_product import ShopProduct
from app.services.price_service import upsert_shop_price
from app.services.verification_service import cast_vote, review_price_report, submit_price_report
from extensions import db


def test_voter_can_flip_confirm_to_flag_and_finalized_blocks_votes(sample_world):
    rep = submit_price_report(sample_world["shop_a"].id, sample_world["var_1kg"].id, sample_world["cust1"].id, 59.0)
    cast_vote(rep.id, sample_world["cust2"].id, "confirm")
    assert db.session.get(PriceReport, rep.id).confirm_count == 1

    cast_vote(rep.id, sample_world["cust2"].id, "flag", comment="Price tag expired")
    updated = db.session.get(PriceReport, rep.id)
    assert updated.confirm_count == 0 and updated.flag_count == 1

    review_price_report(rep.id, sample_world["admin"].id, "expired", reason="Old receipt")
    with pytest.raises(ValueError):
        cast_vote(rep.id, sample_world["cust2"].id, "confirm")


def test_approved_report_without_overwrite_keeps_official_price(sample_world):
    upsert_shop_price(sample_world["shop_a"].id, sample_world["var_1kg"].id, 66.0, sample_world["owner"].id)
    rep = submit_price_report(sample_world["shop_a"].id, sample_world["var_1kg"].id, sample_world["cust1"].id, 60.0)
    review_price_report(rep.id, sample_world["admin"].id, "approved", apply_to_shop_price=False)

    sp = ShopProduct.query.filter_by(shop_id=sample_world["shop_a"].id, variant_id=sample_world["var_1kg"].id).first()
    assert sp.current_price == 66.0
    assert db.session.get(PriceReport, rep.id).status == "approved"
