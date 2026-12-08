"""Tests for community contributor trust ranking helper."""
from app.services.verification_service import (
    get_top_community_contributors,
    review_price_report,
    submit_price_report,
)


def test_top_contributors_ranked_by_trust_score(sample_world):
    rep = submit_price_report(
        sample_world["shop_a"].id,
        sample_world["var_1kg"].id,
        sample_world["cust2"].id,
        59.0,
    )
    review_price_report(rep.id, sample_world["admin"].id, "approved", apply_to_shop_price=False)
    board = get_top_community_contributors(limit=5)
    assert len(board) >= 1
    assert board[0]["trust_score"] >= board[-1]["trust_score"]
