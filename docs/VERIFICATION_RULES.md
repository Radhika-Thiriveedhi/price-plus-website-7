# Verification & Freshness Rules

1. **Exact Variant Matching**: Only items sharing brand, pack quantity, normalized base unit, and packaging are compared side by side.
2. **Freshness Classification**:
   - **Recent**: `0–3 days` since verification
   - **Needs confirmation**: `4–7 days`
   - **Stale**: `> 7 days` (excluded from cheapest rankings by default)
3. **Community Confirmation Threshold**: Reports receiving `>= COMMUNITY_CONFIRM_THRESHOLD` confirmations with zero flags promote to `confirmed` status; two or more flags route to `flagged` for moderator triage.
4. **Reporter Trust Scoring**: Approved reports reward contributors (+5 trust up to 200); rejected submissions deduct trust (-2 down to 20).
