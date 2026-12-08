# PricePulse Architecture

## Overview
PricePulse follows a three-layer Flask application structure separating HTTP delivery, domain services, and relational persistence.

## Directory Layout
- `app/__init__.py` — Application factory, Jinja template filters, security headers, context processors, and error pages.
- `app/models/` — SQLAlchemy ORM entities plus declarative mixins (`ShopVariantMixin`, `VariantLinkMixin`, `ReportLinkMixin`).
- `app/services/` — Pure domain workflows for pricing, variant comparison, verification queue, price history, watchlists, notifications, and CSV exports.
- `app/routes/` — Sixteen feature blueprints serving server-rendered views and diagnostic JSON endpoints.
- `app/utils/` — Stateless currency, date freshness, permission guards, Haversine geo helpers, parsers, and upload/CSV validators.


## Data Separation Principles
- Official shop prices are stored in `shop_products` and versioned immutably in `price_history`.
- Community observations live in `price_reports` with neighbor votes in `price_votes` until approved in `price_verifications`.
