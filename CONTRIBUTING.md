# Contributing to PricePulse

## Development Workflow
1. Create a focused feature or fix branch from `main`.
2. Reuse shared service helpers (`price_service`, `route_helpers`, `_form_macros.html`) rather than duplicating logic.
3. Add or update unit/integration tests under `tests/`.
4. Run quality and smoke checks before opening a pull request:
   - `python scripts/check_quality.py`
   - `python scripts/verify_platform.py`
   - `python -m pytest -v`


## Code Conventions
- Use `db.session.get(Model, id)` or `db.get_or_404(Model, id)` for primary key lookups.
- Sanitize exported CSV text cells via `sanitize_csv_cell`.
- Avoid `innerHTML` mutations in client JavaScript modules.
