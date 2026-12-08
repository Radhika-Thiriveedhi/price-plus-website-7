from sqlalchemy import or_

from extensions import db
from app.models.category import Category
from app.models.product import Product
from app.models.product_variant import ProductVariant
from app.services.notification_service import log_activity
from app.services.price_service import get_verified_active_listings
from app.utils.date_helpers import get_price_freshness
from app.utils.location_helpers import slugify
from app.utils.validators import sanitize_search_query, save_uploaded_file


def _unique_product_slug(base_text: str) -> str:
    base = slugify(base_text)
    candidate = base
    idx = 2
    while Product.query.filter_by(slug=candidate).first() is not None:
        candidate = f"{base}-{idx}"
        idx += 1
    return candidate


def search_products(
    query: str = None,
    category_id: int = None,
    brand: str = None,
    sort: str = "name",
):
    """Search active products by name, brand, SKU, or category."""
    q = Product.query.filter_by(is_active=True)
    clean_query = sanitize_search_query(query)
    if clean_query:
        like_term = f"%{clean_query}%"
        q = q.filter(
            or_(
                Product.name.ilike(like_term),
                Product.brand.ilike(like_term),
                Product.description.ilike(like_term),
                Product.sku_code.ilike(like_term),
            )
        )
    if category_id:
        q = q.filter(Product.category_id == int(category_id))
    if brand:
        q = q.filter(Product.brand.ilike(f"%{brand.strip()}%"))

    if sort == "newest":
        q = q.order_by(Product.created_at.desc())
    elif sort == "brand":
        q = q.order_by(Product.brand.asc(), Product.name.asc())
    else:
        q = q.order_by(Product.name.asc())
    return q.all()


def create_product_with_variant(data: dict, created_by_id: int, image_file=None) -> Product:
    image_filename = (
        save_uploaded_file(image_file, "product_images", prefix="prod")
        if image_file
        else None
    )
    product = Product(
        name=data["name"].strip(),
        brand=data["brand"].strip(),
        slug=_unique_product_slug(f"{data['brand']}-{data['name']}"),
        category_id=int(data["category_id"]),
        sku_code=(data.get("sku_code") or "").strip() or None,
        description=(data.get("description") or "").strip() or None,
        image_filename=image_filename,
        created_by_id=created_by_id,
    )
    db.session.add(product)
    db.session.flush()

    qty_val = float(data.get("quantity_value") or 1.0)
    unit = data.get("unit") or "kg"
    packaging = data.get("packaging_type") or "Pack"
    variant_name = (data.get("variant_name") or "").strip()
    if not variant_name:
        clean_qty = int(qty_val) if qty_val.is_integer() else qty_val
        variant_name = f"{clean_qty} {unit} {packaging}"

    variant = ProductVariant(
        product_id=product.id,
        variant_name=variant_name,
        quantity_value=qty_val,
        unit=unit,
        packaging_type=packaging,
        mrp=float(data["mrp"]) if data.get("mrp") else None,
    )
    variant.sync_normalized_quantity()
    db.session.add(variant)
    log_activity(
        created_by_id,
        "create_product",
        "Product",
        product.id,
        f"Added product {product.display_title} ({variant.variant_name})",
    )
    db.session.commit()
    return product


def add_variant_to_product(product: Product, data: dict, user_id: int) -> ProductVariant:
    variant = ProductVariant(
        product_id=product.id,
        variant_name=data["variant_name"].strip(),
        quantity_value=float(data["quantity_value"]),
        unit=data["unit"],
        packaging_type=data["packaging_type"],
        barcode=(data.get("barcode") or "").strip() or None,
        mrp=float(data["mrp"]) if data.get("mrp") else None,
    )
    variant.sync_normalized_quantity()
    db.session.add(variant)
    db.session.flush()
    log_activity(
        user_id,
        "add_variant",
        "ProductVariant",
        variant.id,
        f"Added variant {variant.variant_name} to {product.display_title}",
    )
    db.session.commit()
    return variant


def get_product_variant_summaries(product: Product) -> list:
    """Return each active variant of a product with its lowest eligible verified price."""
    summaries = []
    for variant in product.active_variants:
        listings = get_verified_active_listings(variant.id)
        eligible = []
        for sp in listings:
            fresh = get_price_freshness(sp.last_updated_at)
            if not fresh["is_stale"]:
                eligible.append((sp, fresh))
        eligible.sort(key=lambda pair: pair[0].current_price)

        lowest_sp, lowest_fresh = eligible[0] if eligible else (None, None)
        highest_sp = eligible[-1][0] if len(eligible) > 1 else None
        summaries.append(
            {
                "variant": variant,
                "eligible_count": len(eligible),
                "total_count": len(listings),
                "lowest_listing": lowest_sp,
                "lowest_freshness": lowest_fresh,
                "highest_listing": highest_sp,
                "lowest_unit_price": (
                    variant.unit_price(lowest_sp.current_price) if lowest_sp else None
                ),
            }
        )
    return summaries


def get_all_active_categories():
    return (
        Category.query.filter_by(is_active=True)
        .order_by(Category.display_order.asc(), Category.name.asc())
        .all()
    )



def get_product_by_slug(slug: str):
    """Look up an active product by its unique URL slug."""
    clean = (slug or "").strip().lower()
    if not clean:
        return None
    return Product.query.filter_by(slug=clean, is_active=True).first()



def get_top_active_categories(limit: int = 6) -> list:
    """Return active categories ordered by display priority and product count."""
    cats = get_all_active_categories()
    ranked = sorted(cats, key=lambda c: (-c.active_product_count, c.display_order, c.name))
    return ranked[: max(1, int(limit))]
