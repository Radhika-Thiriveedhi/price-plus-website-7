from typing import Tuple

CURRENCY_SYMBOLS = {
    "INR": "₹",
    "USD": "$",
    "EUR": "€",
    "GBP": "£",
}


def get_currency_symbol(currency: str = "INR") -> str:
    return CURRENCY_SYMBOLS.get((currency or "INR").upper(), "₹")


def format_currency(amount, currency: str = "INR") -> str:
    """Format numeric price with currency symbol and consistent 2 decimals."""
    if amount is None:
        return "—"
    symbol = get_currency_symbol(currency)
    return f"{symbol}{float(amount):,.2f}"


def normalize_quantity_to_base(quantity_value: float, unit: str) -> Tuple[float, str]:
    """Normalize pack quantity to standard base units (kg, L, or unit) for unit-price math."""
    qty = float(quantity_value or 1.0)
    u = (unit or "unit").strip().lower()
    if u == "g":
        return round(qty / 1000.0, 4), "kg"
    if u == "kg":
        return round(qty, 4), "kg"
    if u == "ml":
        return round(qty / 1000.0, 4), "L"
    if u in {"l", "litre", "liter"}:
        return round(qty, 4), "L"
    if u == "dozen":
        return round(qty * 12.0, 4), "unit"
    return round(qty, 4), "unit"


def calculate_unit_price(
    price: float, normalized_base_qty: float, base_unit: str, currency: str = "INR"
) -> dict:
    """Compute unit price per kg/L/unit for transparent variant value comparison."""
    qty = float(normalized_base_qty or 1.0)
    if qty <= 0:
        qty = 1.0
    unit_val = round(float(price) / qty, 2)
    return {
        "unit_price": unit_val,
        "base_unit": base_unit or "unit",
        "formatted": f"{format_currency(unit_val, currency)}/{base_unit or 'unit'}",
    }



def compute_savings_metrics(reference_price: float, actual_price: float) -> dict:
    """Return absolute and percentage savings relative to a higher reference price."""
    if reference_price is None or actual_price is None or reference_price <= 0:
        return {"savings": 0.0, "savings_pct": 0.0, "is_discount": False}
    diff = round(float(reference_price) - float(actual_price), 2)
    pct = round((diff / float(reference_price)) * 100.0, 1)
    return {
        "savings": max(0.0, diff),
        "savings_pct": max(0.0, pct),
        "is_discount": diff > 0,
    }


def compare_unit_value(unit_price_a: float, unit_price_b: float) -> dict:
    """Compare two normalized unit prices and return percent advantage."""
    if not unit_price_a or not unit_price_b:
        return {"cheaper": "unknown", "pct_diff": 0.0}
    if abs(unit_price_a - unit_price_b) < 0.005:
        return {"cheaper": "equal", "pct_diff": 0.0}
    if unit_price_a < unit_price_b:
        return {"cheaper": "a", "pct_diff": round(((unit_price_b - unit_price_a) / unit_price_b) * 100.0, 1)}
    return {"cheaper": "b", "pct_diff": round(((unit_price_a - unit_price_b) / unit_price_a) * 100.0, 1)}



def format_unit_rate(price: float, base_qty: float, base_unit: str, currency: str = "INR") -> str:
    """Convenience wrapper returning formatted unit price string."""
    return calculate_unit_price(price, base_qty, base_unit, currency)["formatted"]
