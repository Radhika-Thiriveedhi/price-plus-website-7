from datetime import datetime, timezone
from extensions import db


def _utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class PriceVote(db.Model):
    """Community confirmation or flag vote on a submitted price report."""

    __tablename__ = "price_votes"
    __table_args__ = (
        db.UniqueConstraint("price_report_id", "user_id", name="uq_price_vote_report_user"),
    )

    id = db.Column(db.Integer, primary_key=True)
    price_report_id = db.Column(
        db.Integer,
        db.ForeignKey("price_reports.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    vote_type = db.Column(db.String(16), nullable=False)  # confirm | flag
    comment = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=_utcnow)

    price_report = db.relationship("PriceReport", back_populates="votes")
    user = db.relationship("User", back_populates="price_votes")

    def __repr__(self) -> str:
        return f"<PriceVote report={self.price_report_id} user={self.user_id} {self.vote_type}>"
