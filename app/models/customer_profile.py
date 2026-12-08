from datetime import datetime, timezone
from extensions import db


def _utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class CustomerProfile(db.Model):
    """Extended neighborhood preferences and community trust metrics for users."""

    __tablename__ = "customer_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    neighborhood = db.Column(db.String(120), nullable=True)
    city = db.Column(db.String(80), nullable=True, default="Bengaluru")
    pincode = db.Column(db.String(20), nullable=True)
    preferred_radius_km = db.Column(db.Float, nullable=False, default=5.0)
    preferred_currency = db.Column(db.String(8), nullable=False, default="INR")
    bio = db.Column(db.String(320), nullable=True)
    trust_score = db.Column(db.Integer, nullable=False, default=100)
    reports_submitted_count = db.Column(db.Integer, nullable=False, default=0)
    reports_approved_count = db.Column(db.Integer, nullable=False, default=0)
    notify_price_drops = db.Column(db.Boolean, nullable=False, default=True)
    notify_report_updates = db.Column(db.Boolean, nullable=False, default=True)
    updated_at = db.Column(db.DateTime, nullable=False, default=_utcnow, onupdate=_utcnow)

    user = db.relationship("User", back_populates="customer_profile")

    @property
    def accuracy_rate(self) -> int:
        if not self.reports_submitted_count:
            return 100
        return int(round((self.reports_approved_count / self.reports_submitted_count) * 100))

    def __repr__(self) -> str:
        return f"<CustomerProfile user_id={self.user_id} area={self.neighborhood}>"
