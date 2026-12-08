from datetime import datetime, timezone
from extensions import db


def _utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Category(db.Model):
    """Everyday product category (Groceries, Household, Electronics, Dairy, etc.)."""

    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False, index=True)
    slug = db.Column(db.String(96), unique=True, nullable=False, index=True)
    description = db.Column(db.String(255), nullable=True)
    icon_name = db.Column(db.String(40), nullable=False, default="basket")
    display_order = db.Column(db.Integer, nullable=False, default=10)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=_utcnow)

    products = db.relationship("Product", back_populates="category", lazy="dynamic")

    @property
    def active_product_count(self) -> int:
        return self.products.filter_by(is_active=True).count()

    def __repr__(self) -> str:
        return f"<Category {self.name}>"
