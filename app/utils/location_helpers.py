import math
import re
import unicodedata


def slugify(value: str, max_length: int = 120) -> str:
    """Create clean URL-safe ASCII slug from display title."""
    text = unicodedata.normalize("NFKD", str(value or "")).encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^\w\s-]", "", text).strip().lower()
    text = re.sub(r"[-\s]+", "-", text)
    return text[:max_length].strip("-") or "item"


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float):
    """Calculate great-circle distance in kilometers between two GPS points."""
    if None in (lat1, lon1, lat2, lon2):
        return None
    r = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)
    a = (
        math.sin(d_phi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    )
    return round(2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 2)


def matches_area(shop, area_query: str) -> bool:
    if not area_query:
        return True
    needle = area_query.strip().lower()
    haystack = " ".join(
        filter(None, [shop.neighborhood, shop.city, shop.pincode, shop.address_line])
    ).lower()
    return needle in haystack
