import pytest

from extensions import db
from app.models.price_report import PriceReport
from app.models.shop_product import ShopProduct
from app.services.price_service import upsert_shop_price
from app.services.verification_service import cast_vote, review_price_report, submit_price_report
from tests.conftest import login_as


def test_report_submission_voting_and_admin_approval(client, sample_world):
    owner = sample_world["owner"]
    cust1 = sample_world["cust1"]
    cust2 = sample_world["cust2"]
    admin = sample_world["admin"]
    shop_a = sample_world["shop_a"]
    var_1kg = sample_world["var_1kg"]

    upsert_shop_price(shop_a.id, var_1kg.id, 65.0, owner.id)
    rep = submit_price_report(shop_a.id, var_1kg.id, cust1.id, 61.0, notes="Receipt attached")
    assert rep.status == "pending"

    # Self-vote must fail
    with pytest.raises(ValueError):
        cast_vote(rep.id, cust1.id, "confirm")

    # Another user confirms
    cast_vote(rep.id, cust2.id, "confirm", comment="Confirmed in aisle")
    assert db.session.get(PriceReport, rep.id).confirm_count == 1

    # Admin approves and publishes to shop listing
    login_as(client, "admin@test.local")
    review_price_report(rep.id, admin.id, "approved", reason="Valid bill", apply_to_shop_price=True)

    updated_rep = db.session.get(PriceReport, rep.id)
    assert updated_rep.status == "approved"
    sp = ShopProduct.query.filter_by(shop_id=shop_a.id, variant_id=var_1kg.id).first()
    assert sp.current_price == 61.0
    assert sp.price_source == "community_verified"



def test_community_vote_threshold_auto_confirmation_and_flagging(app, sample_world):
    from app.models.user import User
    from extensions import db

    v = sample_world["var_1kg"]
    rep = submit_price_report(sample_world["shop_a"].id, v.id, sample_world["cust1"].id, 58.0)

    extra_users = []
    for i in range(3):
        u = User(full_name=f"Voter {i}", username=f"voter_{i}", email=f"voter_{i}@test.local", role="customer")
        u.set_password("secret123")
        db.session.add(u)
        extra_users.append(u)
    db.session.commit()

    for u in extra_users:
        cast_vote(rep.id, u.id, "confirm")
    assert db.session.get(PriceReport, rep.id).status == "confirmed"

    cast_vote(extra_report := submit_price_report(sample_world["shop_b"].id, v.id, sample_world["cust1"].id, 99.0).id, sample_world["cust2"].id, "flag")
    cast_vote(extra_report, extra_users[0].id, "flag")
    assert db.session.get(PriceReport, extra_report).status == "flagged"



def test_rejected_report_does_not_overwrite_shop_price(client, sample_world):
    owner = sample_world["owner"]
    admin = sample_world["admin"]
    shop_a = sample_world["shop_a"]
    var_1kg = sample_world["var_1kg"]

    upsert_shop_price(shop_a.id, var_1kg.id, 67.0, owner.id)
    rep = submit_price_report(shop_a.id, var_1kg.id, sample_world["cust1"].id, 50.0)
    review_price_report(rep.id, admin.id, "rejected", reason="Blurry receipt")

    sp = ShopProduct.query.filter_by(shop_id=shop_a.id, variant_id=var_1kg.id).first()
    assert sp.current_price == 67.0
    assert db.session.get(PriceReport, rep.id).status == "rejected"
