from datetime import datetime, timezone
from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from extensions import db, login_manager


def _utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class User(UserMixin, db.Model):
    """Application user supporting Customer, Shop Owner, and Administrator roles."""

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(32), nullable=False, default="customer", index=True)
    phone = db.Column(db.String(32), nullable=True)
    avatar_filename = db.Column(db.String(255), nullable=True)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    is_verified = db.Column(db.Boolean, nullable=False, default=True)
    reset_token = db.Column(db.String(128), nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=_utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=_utcnow, onupdate=_utcnow)
    last_login_at = db.Column(db.DateTime, nullable=True)

    # Relationships
    customer_profile = db.relationship(
        "CustomerProfile",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )
    owned_shops = db.relationship(
        "Shop",
        back_populates="owner",
        foreign_keys="Shop.owner_id",
        lazy="dynamic",
    )
    shop_memberships = db.relationship(
        "ShopMember",
        back_populates="user",
        cascade="all, delete-orphan",
        lazy="dynamic",
    )
    price_reports = db.relationship(
        "PriceReport",
        back_populates="reporter",
        foreign_keys="PriceReport.reporter_id",
        lazy="dynamic",
    )
    price_votes = db.relationship(
        "PriceVote",
        back_populates="user",
        cascade="all, delete-orphan",
        lazy="dynamic",
    )
    watchlist_items = db.relationship(
        "Watchlist",
        back_populates="user",
        cascade="all, delete-orphan",
        lazy="dynamic",
    )
    notifications = db.relationship(
        "Notification",
        back_populates="user",
        cascade="all, delete-orphan",
        lazy="dynamic",
    )
    activity_logs = db.relationship(
        "ActivityLog",
        back_populates="user",
        lazy="dynamic",
    )

    def set_password(self, raw_password: str) -> None:
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password: str) -> bool:
        return check_password_hash(self.password_hash, raw_password)

    @property
    def is_admin(self) -> bool:
        return self.role == "admin"

    @property
    def is_shop_owner(self) -> bool:
        return self.role == "shop_owner"

    @property
    def is_customer(self) -> bool:
        return self.role == "customer"

    @property
    def unread_notifications_count(self) -> int:
        return self.notifications.filter_by(is_read=False).count()

    @property
    def role_label(self) -> str:
        return {
            "customer": "Customer",
            "shop_owner": "Shop Owner",
            "admin": "Administrator",
        }.get(self.role, self.role.title())

    def __repr__(self) -> str:
        return f"<User {self.username} ({self.role})>"


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))
