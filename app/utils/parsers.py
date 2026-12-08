"""Safe primitive parsing and lightweight collection pagination helpers."""
from datetime import datetime


def safe_int(value, default: int = 0) -> int:
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return default


def safe_float(value, default: float = 0.0) -> float:
    try:
        return float(str(value).strip())
    except (TypeError, ValueError):
        return default


def clamp(val: float, low: float, high: float) -> float:
    return max(low, min(high, val))


def parse_iso_date(text: str):
    raw = (text or "").strip()
    if not raw:
        return None
    for fmt in ("%Y-%m-%d", "%Y-%m-%dT%H:%M:%S", "%d-%m-%Y"):
        try:
            return datetime.strptime(raw[:19], fmt)
        except ValueError:
            continue
    return None


def paginate_sequence(items: list, page: int = 1, per_page: int = 20) -> dict:
    per = max(1, int(per_page))
    total = len(items)
    total_pages = max(1, (total + per - 1) // per)
    cur = min(max(1, int(page)), total_pages)
    start = (cur - 1) * per
    return {
        "items": items[start : start + per],
        "page": cur,
        "per_page": per,
        "total": total,
        "total_pages": total_pages,
        "has_prev": cur > 1,
        "has_next": cur < total_pages,
    }
