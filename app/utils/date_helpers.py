from datetime import datetime, timezone
from flask import has_app_context, current_app

from app.utils.constants import (
    DEFAULT_FRESHNESS_CONFIRM_DAYS,
    DEFAULT_FRESHNESS_RECENT_DAYS,
)


def utcnow() -> datetime:
    """Return current UTC timestamp as naive datetime compatible with SQLite."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def normalize_dt(dt: datetime) -> datetime:
    if dt is None:
        return utcnow()
    if dt.tzinfo is not None:
        return dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt


def get_freshness_thresholds():
    if has_app_context():
        recent_days = int(
            current_app.config.get("FRESHNESS_RECENT_DAYS", DEFAULT_FRESHNESS_RECENT_DAYS)
        )
        confirm_days = int(
            current_app.config.get(
                "FRESHNESS_NEEDS_CONFIRMATION_DAYS", DEFAULT_FRESHNESS_CONFIRM_DAYS
            )
        )
        return recent_days, confirm_days
    return DEFAULT_FRESHNESS_RECENT_DAYS, DEFAULT_FRESHNESS_CONFIRM_DAYS


def get_price_freshness(updated_at: datetime, now: datetime = None) -> dict:
    """
    Classify price age into configurable freshness tiers:
      - 0..recent_days (default 0-3 days): 'Recent'
      - recent_days+1..confirm_days (default 4-7 days): 'Needs confirmation'
      - >confirm_days (default >7 days): 'Stale'
    """
    ref_now = normalize_dt(now) if now else utcnow()
    dt = normalize_dt(updated_at)
    delta = ref_now - dt
    age_days = max(0, delta.days)

    recent_days, confirm_days = get_freshness_thresholds()

    if age_days == 0:
        age_label = "Updated today"
    elif age_days == 1:
        age_label = "Yesterday"
    else:
        age_label = f"{age_days} days ago"

    if age_days <= recent_days:
        status = "Recent"
        tier = "recent"
        badge_class = "badge-fresh"
        is_stale = False
    elif age_days <= confirm_days:
        status = "Needs confirmation"
        tier = "needs_confirmation"
        badge_class = "badge-warn"
        is_stale = False
    else:
        status = "Stale"
        tier = "stale"
        badge_class = "badge-stale"
        is_stale = True

    return {
        "age_days": age_days,
        "age_label": age_label,
        "status": status,
        "tier": tier,
        "badge_class": badge_class,
        "is_stale": is_stale,
        "formatted_date": dt.strftime("%d %b %Y"),
        "formatted_datetime": dt.strftime("%d %b %Y, %I:%M %p"),
    }


def format_relative_time(dt: datetime) -> str:
    if not dt:
        return "—"
    now = utcnow()
    dt = normalize_dt(dt)
    diff = now - dt
    seconds = int(diff.total_seconds())
    if seconds < 60:
        return "Just now"
    minutes = seconds // 60
    if minutes < 60:
        return f"{minutes}m ago"
    hours = minutes // 60
    if hours < 24:
        return f"{hours}h ago"
    days = diff.days
    if days == 1:
        return "Yesterday"
    if days < 30:
        return f"{days}d ago"
    return dt.strftime("%d %b %Y")



def summarize_freshness_tiers(timestamps: list, now=None) -> dict:
    """Count listings across recent, needs_confirmation, and stale buckets."""
    summary = {"recent": 0, "needs_confirmation": 0, "stale": 0, "total": 0}
    for ts in timestamps:
        if ts is None:
            continue
        tier = get_price_freshness(ts, now)["tier"]
        summary[tier] = summary.get(tier, 0) + 1
        summary["total"] += 1
    return summary



def is_within_days(dt, days: int, reference=None) -> bool:
    """Return True when timestamp falls within the given number of days."""
    if dt is None:
        return False
    clean = normalize_dt(dt)
    ref = normalize_dt(reference) if reference is not None else utcnow()
    return max(0, (ref - clean).days) <= max(0, int(days))
