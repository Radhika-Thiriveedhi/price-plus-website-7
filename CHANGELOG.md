# Changelog

## [1.2.0] - 2026-12-08
### Added
- HTTP security headers middleware (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`, `Cross-Origin-Opener-Policy`).
- JSON diagnostic endpoints across home, products, shops, prices, comparisons, reports, watchlists, and admin dashboards.
- Utility modules (`app/utils/parsers.py`, `app/utils/route_helpers.py`) and declarative ORM mixins (`app/models/mixins.py`).
- QA automation suite (`scripts/check_quality.py`, `scripts/verify_platform.py`) and GitHub Actions CI matrix.

### Security & Refactoring
- Hardened media download path resolution against traversal (`resolve_safe_file`).
- Protected CSV exports against formula injection (`sanitize_csv_cell`).
- Replaced client chart `innerHTML` tooltip markup with safe DOM node creation.
- Migrated all route and test primary-key queries to SQLAlchemy 2.0 `Session.get()` / `db.get_or_404()`.

## [1.0.0] - 2026-12-08
- Initial release of neighborhood ledger, comparison engine, price history trends, and moderation queue.
