import os
from datetime import timedelta

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    """Base configuration for PricePulse."""

    SECRET_KEY = os.environ.get("SECRET_KEY") or "pricepulse-local-market-ledger-2026"
    SQLALCHEMY_DATABASE_URI = (
        os.environ.get("DATABASE_URL")
        or "sqlite:///" + os.path.join(BASE_DIR, "instance", "pricepulse.db")
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # CSRF protection (enabled in production/dev, disabled in testing)
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = 3600

    # Session cookies
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"

    # File upload settings
    UPLOAD_ROOT = os.path.join(BASE_DIR, "uploads")
    PRODUCT_IMAGE_FOLDER = os.path.join(UPLOAD_ROOT, "product_images")
    PRICE_EVIDENCE_FOLDER = os.path.join(UPLOAD_ROOT, "price_evidence")
    SHOP_DOCUMENT_FOLDER = os.path.join(UPLOAD_ROOT, "shop_documents")
    EXPORT_ROOT = os.path.join(BASE_DIR, "exports")
    MAX_CONTENT_LENGTH = 8 * 1024 * 1024  # 8 MB
    ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "gif"}
    ALLOWED_DOCUMENT_EXTENSIONS = {"png", "jpg", "jpeg", "pdf", "webp"}

    # Configurable business logic rules
    DEFAULT_CURRENCY = os.environ.get("PRICEPULSE_CURRENCY", "INR")
    FRESHNESS_RECENT_DAYS = int(os.environ.get("FRESHNESS_RECENT_DAYS", 3))
    FRESHNESS_NEEDS_CONFIRMATION_DAYS = int(
        os.environ.get("FRESHNESS_NEEDS_CONFIRMATION_DAYS", 7)
    )
    COMMUNITY_CONFIRM_THRESHOLD = int(
        os.environ.get("COMMUNITY_CONFIRM_THRESHOLD", 3)
    )
    STALE_EXCLUDED_FROM_CHEAPEST = True
    AUTO_SEED_DEMO_DATA = os.environ.get("PRICEPULSE_AUTO_SEED", "1") == "1"


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False
    SESSION_COOKIE_SAMESITE = "Lax"


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False
    AUTO_SEED_DEMO_DATA = False


config = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
    "default": DevelopmentConfig,
}
