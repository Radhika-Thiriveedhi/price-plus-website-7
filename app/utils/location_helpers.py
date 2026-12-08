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



def validate_coordinates(lat, lon) -> bool:
    """Return True if lat/lon represent finite WGS84 coordinates."""
    if lat is None or lon is None:
        return False
    try:
        lat_f, lon_f = float(lat), float(lon)
    except (TypeError, ValueError):
        return False
    return -90.0 <= lat_f <= 90.0 and -180.0 <= lon_f <= 180.0


def sort_shops_by_distance(shops: list, origin_lat: float, origin_lon: float) -> list:
    """Sort shops having valid coordinates by Haversine km from origin."""
    enriched = []
    for shop in shops:
        if validate_coordinates(shop.latitude, shop.longitude):
            dist = haversine_km(origin_lat, origin_lon, shop.latitude, shop.longitude)
            enriched.append((dist, shop))
    enriched.sort(key=lambda pair: pair[0])
    return [{"shop": s, "distance_km": d} for d, s in enriched]



def validate_shop_phone(phone: str) -> bool:
    """Ensure contact phone contains between 7 and 15 digits."""
    digits = "".join(ch for ch in (phone or "") if ch.isdigit())
    return 7 <= len(digits) <= 15


def normalize_neighborhood(name: str) -> str:
    return " ".join((name or "").strip().split()).title()[:120]
