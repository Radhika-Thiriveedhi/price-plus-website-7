from datetime import datetime, timezone
from extensions import db


def _utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class ShopMember(db.Model):
    """Ownership and staff permissions linking users to shops."""

    __tablename__ = "shop_members"
    __table_args__ = (
        db.UniqueConstraint("shop_id", "user_id", name="uq_shop_member_shop_user"),
    )

    id = db.Column(db.Integer, primary_key=True)
    shop_id = db.Column(
        db.Integer, db.ForeignKey("shops.id", ondelete="CASCADE"), nullable=False
    )
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    member_role = db.Column(db.String(32), nullable=False, default="owner")
    can_update_prices = db.Column(db.Boolean, nullable=False, default=True)
    can_manage_products = db.Column(db.Boolean, nullable=False, default=True)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    joined_at = db.Column(db.DateTime, nullable=False, default=_utcnow)

    shop = db.relationship("Shop", back_populates="members")
    user = db.relationship("User", back_populates="shop_memberships")

    def __repr__(self) -> str:
        return f"<ShopMember shop={self.shop_id} user={self.user_id} role={self.member_role}>"
