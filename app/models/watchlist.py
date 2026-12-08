from datetime import datetime, timezone
from extensions import db


def _utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Watchlist(db.Model):
    """Customer-followed product variants with optional target price alert."""

    __tablename__ = "watchlists"
    __table_args__ = (
        db.UniqueConstraint("user_id", "variant_id", name="uq_watchlist_user_variant"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    variant_id = db.Column(
        db.Integer,
        db.ForeignKey("product_variants.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    target_price = db.Column(db.Float, nullable=True)
    notify_on_drop = db.Column(db.Boolean, nullable=False, default=True)
    notes = db.Column(db.String(200), nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=_utcnow)

    user = db.relationship("User", back_populates="watchlist_items")
    variant = db.relationship("ProductVariant", back_populates="watchlist_items")

    def __repr__(self) -> str:
        return f"<Watchlist user={self.user_id} variant={self.variant_id}>"
