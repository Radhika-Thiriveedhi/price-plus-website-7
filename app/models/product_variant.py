from datetime import datetime, timezone
from extensions import db
from app.utils.currency import normalize_quantity_to_base


def _utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class ProductVariant(db.Model):
    """Exact pack size, unit, and packaging variant used for apples-to-apples comparisons."""

    __tablename__ = "product_variants"

    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(
        db.Integer, db.ForeignKey("products.id", ondelete="CASCADE"), nullable=False, index=True
    )
    variant_name = db.Column(db.String(100), nullable=False)
    quantity_value = db.Column(db.Float, nullable=False)
    unit = db.Column(db.String(20), nullable=False)  # kg, g, l, ml, pack, piece
    normalized_base_qty = db.Column(db.Float, nullable=False)
    base_unit = db.Column(db.String(16), nullable=False)  # kg, L, unit
    packaging_type = db.Column(db.String(40), nullable=False, default="Pack")
    barcode = db.Column(db.String(64), nullable=True)
    mrp = db.Column(db.Float, nullable=True)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=_utcnow)

    product = db.relationship("Product", back_populates="variants")
    shop_products = db.relationship(
        "ShopProduct", back_populates="variant", cascade="all, delete-orphan", lazy="dynamic"
    )
    price_reports = db.relationship(
        "PriceReport", back_populates="variant", cascade="all, delete-orphan", lazy="dynamic"
    )
    price_history = db.relationship(
        "PriceHistory", back_populates="variant", cascade="all, delete-orphan", lazy="dynamic"
    )
    watchlist_items = db.relationship(
        "Watchlist", back_populates="variant", cascade="all, delete-orphan", lazy="dynamic"
    )

    def sync_normalized_quantity(self) -> None:
        base_qty, base_unit = normalize_quantity_to_base(self.quantity_value, self.unit)
        self.normalized_base_qty = base_qty
        self.base_unit = base_unit

    @property
    def full_label(self) -> str:
        product_title = self.product.display_title if self.product else "Product"
        return f"{product_title} – {self.variant_name}"

    @property
    def unit_spec(self) -> str:
        qty = (
            int(self.quantity_value)
            if float(self.quantity_value).is_integer()
            else self.quantity_value
        )
        return f"{qty} {self.unit} ({self.packaging_type})"

    def unit_price(self, listed_price: float) -> float:
        if not self.normalized_base_qty or self.normalized_base_qty <= 0:
            return listed_price
        return round(listed_price / self.normalized_base_qty, 2)

    def __repr__(self) -> str:
        return f"<ProductVariant {self.variant_name} ({self.quantity_value}{self.unit})>"
