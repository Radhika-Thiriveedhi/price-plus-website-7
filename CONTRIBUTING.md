# Contributing to PricePulse

## Development Workflow
1. Create a focused feature or fix branch from `main`.
2. Reuse shared service helpers (`price_service`, `route_helpers`, `_form_macros.html`) rather than duplicating logic.
3. Add or update unit/integration tests under `tests/`.
4. Run quality and smoke checks before opening a pull request:
   - `python scripts/check_quality.py`
   - `python scripts/verify_platform.py`
   - `python -m pytest -v`
