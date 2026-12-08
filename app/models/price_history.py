from datetime import datetime, timezone
from extensions import db


def _utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class PriceHistory(db.Model):
    """Immutable historical record created whenever a verified shop price changes."""

    __tablename__ = "price_history"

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
    price = db.Column(db.Float, nullable=False)
    previous_price = db.Column(db.Float, nullable=True)
    price_change = db.Column(db.Float, nullable=False, default=0.0)
    change_percent = db.Column(db.Float, nullable=False, default=0.0)
    currency = db.Column(db.String(8), nullable=False, default="INR")
    source = db.Column(db.String(32), nullable=False, default="shop_owner")
    recorded_by_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    note = db.Column(db.String(255), nullable=True)
    recorded_at = db.Column(db.DateTime, nullable=False, default=_utcnow, index=True)

    shop = db.relationship("Shop", back_populates="price_history")
    variant = db.relationship("ProductVariant", back_populates="price_history")
    recorded_by = db.relationship("User", foreign_keys=[recorded_by_id])

    @property
    def direction(self) -> str:
        if self.previous_price is None or abs(self.price_change) < 0.001:
            return "initial"
        return "up" if self.price_change > 0 else "down"

    def __repr__(self) -> str:
        return f"<PriceHistory shop={self.shop_id} variant={self.variant_id} price={self.price}>"
