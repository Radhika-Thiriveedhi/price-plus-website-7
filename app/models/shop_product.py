from datetime import datetime, timezone
from extensions import db


def _utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class ShopProduct(db.Model):
    """Verified shop-listed price for an exact product variant at a participating shop."""

    __tablename__ = "shop_products"
    __table_args__ = (
        db.UniqueConstraint("shop_id", "variant_id", name="uq_shop_product_shop_variant"),
    )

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
    current_price = db.Column(db.Float, nullable=False)
    currency = db.Column(db.String(8), nullable=False, default="INR")
    in_stock = db.Column(db.Boolean, nullable=False, default=True)
    price_source = db.Column(
        db.String(32), nullable=False, default="shop_owner"
    )  # shop_owner | community_verified
    verification_status = db.Column(
        db.String(32), nullable=False, default="verified"
    )  # verified | pending | expired | rejected
    last_updated_at = db.Column(db.DateTime, nullable=False, default=_utcnow, index=True)
    updated_by_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    notes = db.Column(db.String(255), nullable=True)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=_utcnow)

    shop = db.relationship("Shop", back_populates="shop_products")
    variant = db.relationship("ProductVariant", back_populates="shop_products")
    updated_by = db.relationship("User", foreign_keys=[updated_by_id])

    @property
    def source_label(self) -> str:
        return (
            "Shop Owner"
            if self.price_source == "shop_owner"
            else "Community Verified"
        )

    @property
    def unit_price(self) -> float:
        if self.variant:
            return self.variant.unit_price(self.current_price)
        return self.current_price

    def __repr__(self) -> str:
        return f"<ShopProduct shop={self.shop_id} variant={self.variant_id} price={self.current_price}>"
