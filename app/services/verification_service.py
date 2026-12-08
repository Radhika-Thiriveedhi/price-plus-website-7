from datetime import datetime
from flask import current_app, has_app_context

from extensions import db
from app.models.price_report import PriceReport
from app.models.price_verification import PriceVerification
from app.models.price_vote import PriceVote
from app.models.product_variant import ProductVariant
from app.models.shop import Shop
from app.models.shop_product import ShopProduct
from app.services.notification_service import create_notification, log_activity
from app.services.price_service import upsert_shop_price
from app.utils.constants import DEFAULT_COMMUNITY_CONFIRM_THRESHOLD
from app.utils.currency import format_currency
from app.utils.date_helpers import utcnow
from app.utils.validators import save_uploaded_file, validate_positive_price


def _confirm_threshold() -> int:
    if has_app_context():
        return int(
            current_app.config.get(
                "COMMUNITY_CONFIRM_THRESHOLD", DEFAULT_COMMUNITY_CONFIRM_THRESHOLD
            )
        )
    return DEFAULT_COMMUNITY_CONFIRM_THRESHOLD


def submit_price_report(
    shop_id: int,
    variant_id: int,
    reporter_id: int,
    reported_price: float,
    observed_date=None,
    evidence_file=None,
    notes: str = None,
    currency: str = "INR",
) -> PriceReport:
    """
    Record a community-submitted price observation.

    IMPORTANT (Rule C): Never overwrites ShopProduct.current_price automatically.
    Stored separately in price_reports until reviewed/approved.
    """
    clean_price = validate_positive_price(reported_price)
    shop = db.session.get(Shop, shop_id)
    variant = db.session.get(ProductVariant, variant_id)
    if not shop or not variant:
        raise ValueError("Selected shop or product variant does not exist.")

    current_listing = ShopProduct.query.filter_by(
        shop_id=shop_id, variant_id=variant_id, is_active=True
    ).first()
    snapshot_price = current_listing.current_price if current_listing else None

    obs_dt = utcnow()
    if observed_date is not None:
        if isinstance(observed_date, datetime):
            obs_dt = observed_date.replace(tzinfo=None)
        else:
            obs_dt = datetime.combine(observed_date, utcnow().time())

    evidence_name = (
        save_uploaded_file(evidence_file, "price_evidence", prefix="bill")
        if evidence_file
        else None
    )

    report = PriceReport(
        shop_id=shop_id,
        variant_id=variant_id,
        reporter_id=reporter_id,
        reported_price=clean_price,
        listed_price_at_report=snapshot_price,
        currency=currency,
        observed_date=obs_dt,
        evidence_filename=evidence_name,
        notes=(notes or "").strip() or None,
        status="pending",
    )
    db.session.add(report)
    db.session.flush()

    # Update reporter profile counts
    from app.models.customer_profile import CustomerProfile

    profile = CustomerProfile.query.filter_by(user_id=reporter_id).first()
    if profile:
        profile.reports_submitted_count += 1

    if shop.owner_id and shop.owner_id != reporter_id:
        create_notification(
            user_id=shop.owner_id,
            title=f"New community price report for {shop.name}",
            message=(
                f"A shopper reported {variant.full_label} at "
                f"{format_currency(clean_price, currency)}. Review it in your dashboard."
            ),
            notification_type="verification",
            link_url=f"/price-reports/{report.id}",
        )

    log_activity(
        reporter_id,
        "submit_price_report",
        "PriceReport",
        report.id,
        f"Reported {variant.full_label} at {shop.name}: {format_currency(clean_price, currency)}",
    )
    db.session.commit()
    return report


def cast_vote(report_id: int, user_id: int, vote_type: str, comment: str = None):
    """Allow community members to confirm or flag another user's price report."""
    if vote_type not in {"confirm", "flag"}:
        raise ValueError("Vote type must be 'confirm' or 'flag'.")

    report = db.session.get(PriceReport, report_id)
    if not report:
        raise ValueError("Price report not found.")
    if report.reporter_id == user_id:
        raise ValueError("You cannot confirm or flag your own report.")
    if report.status in {"approved", "rejected", "expired"}:
        raise ValueError("This report has already been finalized.")

    existing = PriceVote.query.filter_by(price_report_id=report_id, user_id=user_id).first()
    if existing:
        existing.vote_type = vote_type
        if comment:
            existing.comment = comment[:255]
    else:
        vote = PriceVote(
            price_report_id=report_id,
            user_id=user_id,
            vote_type=vote_type,
            comment=(comment or "")[:255] or None,
        )
        db.session.add(vote)

    db.session.flush()
    report.confirm_count = PriceVote.query.filter_by(
        price_report_id=report_id, vote_type="confirm"
    ).count()
    report.flag_count = PriceVote.query.filter_by(
        price_report_id=report_id, vote_type="flag"
    ).count()

    if report.flag_count >= 2:
        report.status = "flagged"
    elif report.confirm_count >= _confirm_threshold() and report.flag_count == 0:
        report.status = "confirmed"
    else:
        report.status = "pending"

    log_activity(
        user_id,
        f"vote_{vote_type}",
        "PriceReport",
        report.id,
        f"Voted '{vote_type}' on report #{report.id}",
    )
    db.session.commit()
    return report


def review_price_report(
    report_id: int,
    reviewer_id: int,
    decision: str,
    reason: str = None,
    apply_to_shop_price: bool = True,
) -> PriceReport:
    """Admin or authorized reviewer verifies, rejects, or expires a community report."""
    if decision not in {"approved", "rejected", "expired", "flagged"}:
        raise ValueError("Invalid verification decision.")

    report = db.session.get(PriceReport, report_id)
    if not report:
        raise ValueError("Price report not found.")

    verification = PriceVerification(
        price_report_id=report.id,
        reviewer_id=reviewer_id,
        decision=decision,
        apply_to_shop_price=bool(apply_to_shop_price and decision == "approved"),
        reason=(reason or "").strip() or None,
    )
    db.session.add(verification)
    report.status = decision

    from app.models.customer_profile import CustomerProfile

    reporter_profile = CustomerProfile.query.filter_by(user_id=report.reporter_id).first()

    if decision == "approved":
        if reporter_profile:
            reporter_profile.reports_approved_count += 1
            reporter_profile.trust_score = min(200, reporter_profile.trust_score + 5)

        if apply_to_shop_price:
            upsert_shop_price(
                shop_id=report.shop_id,
                variant_id=report.variant_id,
                price=report.reported_price,
                updated_by_id=reviewer_id,
                in_stock=True,
                price_source="community_verified",
                verification_status="verified",
                note=f"Approved community report #{report.id}",
                currency=report.currency,
                last_updated_at=report.observed_date,
            )

        create_notification(
            user_id=report.reporter_id,
            title="Your price report was approved!",
            message=(
                f"Your reported price of {format_currency(report.reported_price, report.currency)} "
                f"for {report.variant.full_label} at {report.shop.name} was verified."
            ),
            notification_type="report_status",
            link_url=f"/compare/{report.variant_id}",
        )
    elif decision in {"rejected", "expired"}:
        if reporter_profile and decision == "rejected":
            reporter_profile.trust_score = max(20, reporter_profile.trust_score - 2)
        create_notification(
            user_id=report.reporter_id,
            title=f"Price report {decision}",
            message=(
                f"Your report for {report.variant.full_label} at {report.shop.name} was marked {decision}."
                + (f" Reason: {reason}" if reason else "")
            ),
            notification_type="report_status",
            link_url=f"/price-reports/{report.id}",
        )

    log_activity(
        reviewer_id,
        f"report_{decision}",
        "PriceReport",
        report.id,
        f"Marked report #{report.id} as {decision}" + (f" ({reason})" if reason else ""),
    )
    db.session.commit()
    return report



def get_top_community_contributors(limit: int = 10) -> list:
    """Return top active customer contributors ranked by trust score and approved reports."""
    from app.models.customer_profile import CustomerProfile

    profiles = (
        CustomerProfile.query.order_by(
            CustomerProfile.trust_score.desc(),
            CustomerProfile.reports_approved_count.desc(),
        )
        .limit(max(1, int(limit)))
        .all()
    )
    return [
        {
            "user_id": p.user_id,
            "full_name": p.user.full_name if p.user else "Shopper",
            "neighborhood": p.neighborhood or "Bengaluru",
            "trust_score": p.trust_score,
            "approved_reports": p.reports_approved_count,
        }
        for p in profiles
        if p.user and p.user.is_active
    ]



def get_report_status_breakdown() -> dict:
    """Count community price reports across verification lifecycle statuses."""
    statuses = ("pending", "confirmed", "approved", "rejected", "flagged", "expired")
    return {st: PriceReport.query.filter_by(status=st).count() for st in statuses}
