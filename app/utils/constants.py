ROLE_CUSTOMER = "customer"
ROLE_SHOP_OWNER = "shop_owner"
ROLE_ADMIN = "admin"
ALL_ROLES = (ROLE_CUSTOMER, ROLE_SHOP_OWNER, ROLE_ADMIN)

SHOP_STATUS_PENDING = "pending"
SHOP_STATUS_APPROVED = "approved"
SHOP_STATUS_REJECTED = "rejected"
SHOP_STATUS_SUSPENDED = "suspended"

REPORT_STATUS_PENDING = "pending"
REPORT_STATUS_CONFIRMED = "confirmed"
REPORT_STATUS_APPROVED = "approved"
REPORT_STATUS_REJECTED = "rejected"
REPORT_STATUS_FLAGGED = "flagged"
REPORT_STATUS_EXPIRED = "expired"

PRICE_SOURCE_OWNER = "shop_owner"
PRICE_SOURCE_COMMUNITY = "community_verified"

DEFAULT_FRESHNESS_RECENT_DAYS = 3
DEFAULT_FRESHNESS_CONFIRM_DAYS = 7
DEFAULT_COMMUNITY_CONFIRM_THRESHOLD = 3

UNIT_CHOICES = [
    ("kg", "Kilogram (kg)"),
    ("g", "Gram (g)"),
    ("l", "Litre (L)"),
    ("ml", "Millilitre (ml)"),
    ("pack", "Pack"),
    ("piece", "Piece / Unit"),
    ("dozen", "Dozen (12)"),
]

PACKAGING_CHOICES = [
    ("Pouch", "Pouch"),
    ("Bag", "Bag / Sack"),
    ("Bottle", "Bottle"),
    ("Jar", "Jar / Tub"),
    ("Box", "Box / Carton"),
    ("Pack", "Multi-Pack"),
    ("Unit", "Single Unit"),
    ("Loose", "Loose / Bulk"),
]

SHOP_TYPE_CHOICES = [
    ("Kirana & Groceries", "Kirana & Groceries"),
    ("Supermarket", "Supermarket"),
    ("Mini-Mart", "Neighborhood Mini-Mart"),
    ("Dairy & Bakery", "Dairy & Bakery"),
    ("Household & Hardware", "Household & Hardware"),
    ("Electronics & Utilities", "Electronics & Utilities"),
]

CATEGORY_ICON_CHOICES = [
    ("basket", "Groceries & Staples"),
    ("cup", "Beverages & Dairy"),
    ("spray", "Household & Cleaning"),
    ("spark", "Personal Care"),
    ("bulb", "Electronics & Utilities"),
    ("tag", "General Essentials"),
]
