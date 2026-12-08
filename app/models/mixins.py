"""Shared SQLAlchemy column mixins to avoid duplicate FK definitions."""
from sqlalchemy.orm import declared_attr

from extensions import db


class PrimaryKeyMixin:
    @declared_attr
    def id(cls):
        return db.Column(db.Integer, primary_key=True)


class VariantLinkMixin(PrimaryKeyMixin):
    @declared_attr
    def variant_id(cls):
        return db.Column(
            db.Integer,
            db.ForeignKey("product_variants.id", ondelete="CASCADE"),
            nullable=False,
            index=True,
        )


class ShopVariantMixin(VariantLinkMixin):
    @declared_attr
    def shop_id(cls):
        return db.Column(
            db.Integer,
            db.ForeignKey("shops.id", ondelete="CASCADE"),
            nullable=False,
            index=True,
        )


class ReportLinkMixin(PrimaryKeyMixin):
    @declared_attr
    def price_report_id(cls):
        return db.Column(
            db.Integer,
            db.ForeignKey("price_reports.id", ondelete="CASCADE"),
            nullable=False,
            index=True,
        )
