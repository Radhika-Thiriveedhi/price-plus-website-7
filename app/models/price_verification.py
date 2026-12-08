from datetime import datetime, timezone
from extensions import db


def _utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class PriceVerification(db.Model):
    """Audit log of administrator or owner verification decisions on price reports."""

    __tablename__ = "price_verifications"

    id = db.Column(db.Integer, primary_key=True)
    price_report_id = db.Column(
        db.Integer,
        db.ForeignKey("price_reports.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    reviewer_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    decision = db.Column(
        db.String(32), nullable=False
    )  # approved | rejected | expired | flagged
    apply_to_shop_price = db.Column(db.Boolean, nullable=False, default=True)
    reason = db.Column(db.Text, nullable=True)
    verified_at = db.Column(db.DateTime, nullable=False, default=_utcnow)

    price_report = db.relationship("PriceReport", back_populates="verifications")
    reviewer = db.relationship("User", foreign_keys=[reviewer_id])

    def __repr__(self) -> str:
        return f"<PriceVerification report={self.price_report_id} decision={self.decision}>"
