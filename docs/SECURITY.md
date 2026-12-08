# Security Design

## Protections Implemented
- **CSRF Protection**: Enabled globally via `Flask-WTF` (`WTF_CSRF_ENABLED = True` in non-test environments).
- **Security Headers**: Responses set `X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`, `Referrer-Policy`, `Permissions-Policy`, and `Cross-Origin-Opener-Policy`.
- **Role-Based Access Control**: `@admin_required`, `@shop_owner_required`, and `_has_shop_permission` isolate shop mutations and moderation endpoints.
- **Path Traversal Guard**: `resolve_safe_file` verifies `os.path.realpath` containment before serving uploaded files.
- **CSV Formula Neutralization**: `sanitize_csv_cell` escapes leading `=`, `+`, `-`, `@`, tab, and CR prefixes before writing downloadable CSV reports.
- **Safe Chart DOM Construction**: `app/static/js/charts.js` updates hover tooltips via `document.createElement` and `textContent` rather than `innerHTML`.
