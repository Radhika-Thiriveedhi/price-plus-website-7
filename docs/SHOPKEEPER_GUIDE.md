# Shopkeeper Onboarding & Inventory Guide

## Registering Your Store
1. Sign up via `/register/shop-owner` with valid address and neighborhood details.
2. Stores enter a `pending` state until verified by a PricePulse administrator.
3. Once `approved`, your shelf prices participate in `/compare` and `/cheapest-shops`.

## Managing Shelf Prices
- Use `/prices/add` to publish verified item pricing per exact variant.
- Use quick inline updates from `/dashboard/shop-owner` or `/shops/<id>/products` to update prices cleanly and log historical entries.
- Toggle stock status (`In Stock` / `Out`) immediately whenever shelf inventory changes.


## Keeping Listings Eligible
Refresh shelf prices within every `FRESHNESS_RECENT_DAYS`–`FRESHNESS_NEEDS_CONFIRMATION_DAYS` window so your store never becomes marked `Stale` (`>7 days`).
