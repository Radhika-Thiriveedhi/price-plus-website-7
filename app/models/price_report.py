from datetime import datetime, timezone
from extensions import db


def _utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class PriceReport(db.Model):
    """Community-submitted price report stored separately from verified shop prices."""

    __tablename__ = "price_reports"

    id = db.Column(db.Integer, primary_key=True)
    shop_id = db.Column(
        db.Integer, db.ForeignKey("shops.id", ondelete="CASCADE"), nullable=False, index=True
    )
    variant_id = db.Column(
        db.Integer,
        db.ForeignKey("product_variants.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    reporter_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    reported_price = db.Column(db.Float, nullable=False)
    listed_price_at_report = db.Column(db.Float, nullable=True)
    currency = db.Column(db.String(8), nullable=False, default="INR")
    observed_date = db.Column(db.DateTime, nullable=False, default=_utcnow)
    evidence_filename = db.Column(db.String(255), nullable=True)
    notes = db.Column(db.Text, nullable=True)
    status = db.Column(
        db.String(32), nullable=False, default="pending", index=True
    )  # pending | confirmed | approved | rejected | flagged | expired
    confirm_count = db.Column(db.Integer, nullable=False, default=0)
    flag_count = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(db.DateTime, nullable=False, default=_utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=_utcnow, onupdate=_utcnow)

    shop = db.relationship("Shop", back_populates="price_reports")
    variant = db.relationship("ProductVariant", back_populates="price_reports")
    reporter = db.relationship("User", back_populates="price_reports", foreign_keys=[reporter_id])
    votes = db.relationship(
        "PriceVote", back_populates="price_report", cascade="all, delete-orphan", lazy="dynamic"
    )
    verifications = db.relationship(
        "PriceVerification",
        back_populates="price_report",
        cascade="all, delete-orphan",
        order_by="PriceVerification.verified_at.desc()",
    )

    @property
    def price_difference(self):
        if self.listed_price_at_report is None:
            return None
        return round(self.reported_price - self.listed_price_at_report, 2)

    @property
    def is_reviewable(self) -> bool:
        return self.status in {"pending", "confirmed", "flagged"}

    def user_vote(self, user_id: int):
        if not user_id:
            return None
        return self.votes.filter_by(user_id=user_id).first()

    def __repr__(self) -> str:
        return f"<PriceReport #{self.id} shop={self.shop_id} price={self.reported_price} ({self.status})>"
