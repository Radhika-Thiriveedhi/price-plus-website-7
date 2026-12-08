# PricePulse JSON & Export Endpoints

| Endpoint | Auth | Purpose |
| :--- | :--- | :--- |
| `GET /health` | Public | Application liveness status |
| `GET /api/stats` | Public | Platform entity and freshness counters |
| `GET /products/api/list` | Public | Filtered active product catalog (`q`, `category_id`, `brand`, `sort`) |
| `GET /shops/api/list` | Public | Approved neighborhood shop directory |
| `GET /shops/<id>/api/inventory` | Public (Approved) | Shop shelf inventory with freshness tier |
| `GET /prices/api/list` | Public | Verified price directory filtered by shop and freshness |
| `GET /compare/<variant_id>/api` | Public | Variant comparison stats, lowest price, and savings % |
| `GET /price-reports/api/list` | Public | Recent community reports and confirmation counts |
| `GET /watchlist/api/list` | Login Required | User watchlist status and target alerts |
| `GET /admin/api/overview` | Admin Only | Queue backlog and moderation metrics |


## CSV Exports
- `GET /compare/<variant_id>/export` — Eligible comparison breakdown for an exact product variant.
- `GET /price-history/<variant_id>/export` — 365-day chronological price movements.
- `GET /reports/shop-performance/export` — Participating shop freshness and cheapest-win scorecards.
