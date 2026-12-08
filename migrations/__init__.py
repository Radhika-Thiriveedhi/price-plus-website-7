"""Lightweight SQLite schema helper for PricePulse."""

from extensions import db


def init_database(app):
    """Ensure all database tables exist for the current SQLAlchemy metadata."""
    with app.app_context():
        db.create_all()
