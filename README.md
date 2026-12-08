# PricePulse — Local Price Comparison & Community Reporting

PricePulse is a community-driven neighborhood price comparison platform built with **Python, Flask, SQLite, HTML5, CSS3, JavaScript, and Bootstrap 5**. It requires **zero paid APIs or external API keys** and runs completely locally.

## User Roles & Capabilities

| Role | Responsibilities |
| :--- | :--- |
| **Customer** | Search products & exact pack variants, compare eligible shop prices, view price history & trends, submit community price reports with bill photos, confirm/flag other reports, and manage target-price watchlists. |
| **Shop Owner** | Register local shops, publish and update verified shelf prices directly from their dashboard, manage product stock status, and track community reports for their stores. |
| **Administrator** | Moderate users and role assignments, approve/suspend shop registrations, manage categories & products, review flagged/confirmed price reports in the verification queue, and audit system activity logs. |

## Core Business Logic

1. **Equivalent Product Variant Comparison**: Never mixes `500 g` with `1 kg`. Comparisons group strictly identical brand, quantity, and packaging (`ProductVariant`), alongside standardized unit prices (`₹/kg`, `₹/L`, `₹/unit`).
2. **Configurable Price Freshness**:
   - `0–3 days`: **Recent** (`Updated today`, `Yesterday`, etc.)
   - `4–7 days`: **Needs confirmation**
   - `> 7 days`: **Stale**
   Thresholds can be customized via `FRESHNESS_RECENT_DAYS` and `FRESHNESS_NEEDS_CONFIRMATION_DAYS`.
3. **Separation of Reported vs. Verified Prices**: Community price reports go to `price_reports` and never overwrite a shop owner's verified price until confirmed and approved by a moderator.
4. **Eligible Cheapest Price Calculation**: Cheapest-price rankings exclude rejected, expired, out-of-stock, and stale (`> 7 days`) listings, displaying the last-updated date right next to the lowest price.

## Quickstart

```bash
pip install -r requirements.txt
python run.py
```

Open `http://127.0.0.1:5000` in your browser. On first startup, `instance/pricepulse.db` is created and populated with realistic neighborhood shops, products, multi-day price history, and sample reports.

### Demo Accounts

- **Customer**: `ananya@pricepulse.local` / `customer123`
- **Shop Owner**: `lakshmi@pricepulse.local` / `owner123`
- **Administrator**: `admin@pricepulse.local` / `admin123`

## Running Tests & Quality Gates

```bash
python -m pytest -v
python scripts/check_quality.py
```


## Quality, Smoke Verification & Architecture
- See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md), [`docs/SECURITY.md`](docs/SECURITY.md), and [`docs/API_REFERENCE.md`](docs/API_REFERENCE.md).
- Run static and runtime quality gates:
```bash
python scripts/check_quality.py
python scripts/verify_platform.py
python -m pytest -v
```
