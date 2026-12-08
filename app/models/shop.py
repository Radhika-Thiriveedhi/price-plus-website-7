from datetime import datetime, timezone
from extensions import db


def _utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Shop(db.Model):
    """Local participating shop where products are stocked and priced."""

    __tablename__ = "shops"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(140), nullable=False, index=True)
    slug = db.Column(db.String(160), unique=True, nullable=False, index=True)
    owner_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    shop_type = db.Column(db.String(64), nullable=False, default="Kirana & Groceries")
    description = db.Column(db.Text, nullable=True)
    address_line = db.Column(db.String(255), nullable=False)
    neighborhood = db.Column(db.String(120), nullable=False, index=True)
    city = db.Column(db.String(80), nullable=False, default="Bengaluru")
    pincode = db.Column(db.String(20), nullable=False)
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    phone = db.Column(db.String(32), nullable=False)
    email = db.Column(db.String(120), nullable=True)
    opening_hours = db.Column(db.String(120), nullable=False, default="7:30 AM – 9:30 PM")
    verification_status = db.Column(
        db.String(32), nullable=False, default="pending", index=True
    )
    document_filename = db.Column(db.String(255), nullable=True)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=_utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=_utcnow, onupdate=_utcnow)

    owner = db.relationship("User", back_populates="owned_shops", foreign_keys=[owner_id])
    members = db.relationship(
        "ShopMember", back_populates="shop", cascade="all, delete-orphan", lazy="dynamic"
    )
    shop_products = db.relationship(
        "ShopProduct", back_populates="shop", cascade="all, delete-orphan", lazy="dynamic"
    )
    price_reports = db.relationship(
        "PriceReport", back_populates="shop", cascade="all, delete-orphan", lazy="dynamic"
    )
    price_history = db.relationship(
        "PriceHistory", back_populates="shop", cascade="all, delete-orphan", lazy="dynamic"
    )

    @property
    def is_approved(self) -> bool:
        return self.verification_status == "approved" and self.is_active

    @property
    def full_address(self) -> str:
        return f"{self.address_line}, {self.neighborhood}, {self.city} - {self.pincode}"

    @property
    def active_listings_count(self) -> int:
        return self.shop_products.filter_by(is_active=True).count()

    def __repr__(self) -> str:
        return f"<Shop {self.name} ({self.verification_status})>"
