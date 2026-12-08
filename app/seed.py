from datetime import timedelta

from extensions import db
from app.models.activity_log import ActivityLog
from app.models.category import Category
from app.models.customer_profile import CustomerProfile
from app.models.notification import Notification
from app.models.price_history import PriceHistory
from app.models.price_report import PriceReport
from app.models.price_verification import PriceVerification
from app.models.price_vote import PriceVote
from app.models.product import Product
from app.models.product_variant import ProductVariant
from app.models.shop import Shop
from app.models.shop_member import ShopMember
from app.models.shop_product import ShopProduct
from app.models.user import User
from app.models.watchlist import Watchlist
from app.utils.date_helpers import utcnow
from app.utils.location_helpers import slugify


def seed_demo_data():
    """Populate realistic neighborhood data if the database is empty."""
    if User.query.first() is not None:
        return

    now = utcnow()

    # 1. Users
    admin = User(
        full_name="Meera Krishnan",
        username="pricepulse_admin",
        email="admin@pricepulse.local",
        role="admin",
        phone="+91 98450 11220",
    )
    admin.set_password("admin123")

    owner1 = User(
        full_name="Lakshmi Narayanan",
        username="lakshmi_mart",
        email="lakshmi@pricepulse.local",
        role="shop_owner",
        phone="+91 98451 33445",
    )
    owner1.set_password("owner123")

    owner2 = User(
        full_name="Vikram Hegde",
        username="vikram_stores",
        email="vikram@pricepulse.local",
        role="shop_owner",
        phone="+91 98452 77889",
    )
    owner2.set_password("owner123")

    customer1 = User(
        full_name="Ananya Rao",
        username="ananya_rao",
        email="ananya@pricepulse.local",
        role="customer",
        phone="+91 99001 44556",
    )
    customer1.set_password("customer123")

    customer2 = User(
        full_name="Rohan Kulkarni",
        username="rohan_k",
        email="rohan@pricepulse.local",
        role="customer",
        phone="+91 99002 66778",
    )
    customer2.set_password("customer123")

    db.session.add_all([admin, owner1, owner2, customer1, customer2])
    db.session.flush()

    db.session.add_all(
        [
            CustomerProfile(
                user_id=customer1.id,
                neighborhood="Indiranagar",
                city="Bengaluru",
                pincode="560038",
                preferred_radius_km=5.0,
                trust_score=115,
                reports_submitted_count=4,
                reports_approved_count=3,
                bio="Weekly grocery shopper tracking rice, oil, and dairy prices around 100ft Road.",
            ),
            CustomerProfile(
                user_id=customer2.id,
                neighborhood="Jayanagar",
                city="Bengaluru",
                pincode="560011",
                preferred_radius_km=4.0,
                trust_score=105,
                reports_submitted_count=2,
                reports_approved_count=1,
            ),
            CustomerProfile(
                user_id=owner1.id,
                neighborhood="Indiranagar",
                city="Bengaluru",
                pincode="560038",
            ),
            CustomerProfile(
                user_id=owner2.id,
                neighborhood="Koramangala",
                city="Bengaluru",
                pincode="560095",
            ),
            CustomerProfile(
                user_id=admin.id,
                neighborhood="Malleswaram",
                city="Bengaluru",
                pincode="560003",
            ),
        ]
    )

    # 2. Shops
    shop_lakshmi = Shop(
        name="Lakshmi Provision Store",
        slug="lakshmi-provision-store",
        owner_id=owner1.id,
        shop_type="Kirana & Groceries",
        description="Family-run neighborhood provision store stocked with daily staples, grains, and cold-pressed oils.",
        address_line="42, 12th Main Road, HAL 2nd Stage",
        neighborhood="Indiranagar",
        city="Bengaluru",
        pincode="560038",
        latitude=12.9716,
        longitude=77.6412,
        phone="+91 80 2521 4401",
        email="lakshmi.provisions@pricepulse.local",
        opening_hours="7:00 AM – 9:30 PM",
        verification_status="approved",
    )
    shop_annapurna = Shop(
        name="Annapurna Kirana & Mart",
        slug="annapurna-kirana-mart",
        owner_id=owner1.id,
        shop_type="Kirana & Groceries",
        description="High-turnover kirana store known for competitive sack rice, dal, and flour rates.",
        address_line="18, 9th Main, 4th Block",
        neighborhood="Jayanagar",
        city="Bengaluru",
        pincode="560011",
        latitude=12.9299,
        longitude=77.5838,
        phone="+91 80 2663 8190",
        email="annapurna@pricepulse.local",
        opening_hours="7:30 AM – 9:45 PM",
        verification_status="approved",
    )
    shop_freshbasket = Shop(
        name="FreshBasket Neighbourhood Market",
        slug="freshbasket-neighbourhood-market",
        owner_id=owner2.id,
        shop_type="Supermarket",
        description="Self-service local supermarket carrying packaged groceries, dairy, home care, and small electronics.",
        address_line="104, 80 Feet Road, 6th Block",
        neighborhood="Koramangala",
        city="Bengaluru",
        pincode="560095",
        latitude=12.9352,
        longitude=77.6245,
        phone="+91 80 4120 7732",
        email="freshbasket@pricepulse.local",
        opening_hours="8:00 AM – 10:30 PM",
        verification_status="approved",
    )
    shop_balaji = Shop(
        name="Sri Balaji Superette",
        slug="sri-balaji-superette",
        owner_id=owner2.id,
        shop_type="Mini-Mart",
        description="Clean neighborhood mini-mart updating shelf prices every morning.",
        address_line="77, 8th Cross Road, Sampige Rd",
        neighborhood="Malleswaram",
        city="Bengaluru",
        pincode="560003",
        latitude=13.0031,
        longitude=77.5643,
        phone="+91 80 2334 5521",
        email="balaji.mart@pricepulse.local",
        opening_hours="7:00 AM – 9:30 PM",
        verification_status="approved",
    )
    shop_greenleaf = Shop(
        name="GreenLeaf Daily Needs",
        slug="greenleaf-daily-needs",
        owner_id=owner1.id,
        shop_type="Dairy & Bakery",
        description="Neighborhood dairy counter and essentials store on 27th Main.",
        address_line="19, 27th Main Road, Sector 2",
        neighborhood="HSR Layout",
        city="Bengaluru",
        pincode="560102",
        latitude=12.9121,
        longitude=77.6446,
        phone="+91 80 4092 1834",
        email="greenleaf@pricepulse.local",
        opening_hours="6:30 AM – 9:00 PM",
        verification_status="approved",
    )
    shop_pending = Shop(
        name="Kaveri Home & Hardware",
        slug="kaveri-home-hardware",
        owner_id=owner2.id,
        shop_type="Electronics & Utilities",
        description="Local lighting, batteries, extension cords, and home hardware store.",
        address_line="55, 24th Main, 2nd Phase",
        neighborhood="JP Nagar",
        city="Bengaluru",
        pincode="560078",
        phone="+91 80 2658 9940",
        opening_hours="9:00 AM – 8:30 PM",
        verification_status="pending",
    )
    db.session.add_all(
        [
            shop_lakshmi,
            shop_annapurna,
            shop_freshbasket,
            shop_balaji,
            shop_greenleaf,
            shop_pending,
        ]
    )
    db.session.flush()

    db.session.add_all(
        [
            ShopMember(shop_id=shop_lakshmi.id, user_id=owner1.id, member_role="owner"),
            ShopMember(shop_id=shop_annapurna.id, user_id=owner1.id, member_role="owner"),
            ShopMember(shop_id=shop_greenleaf.id, user_id=owner1.id, member_role="owner"),
            ShopMember(shop_id=shop_freshbasket.id, user_id=owner2.id, member_role="owner"),
            ShopMember(shop_id=shop_balaji.id, user_id=owner2.id, member_role="owner"),
            ShopMember(shop_id=shop_pending.id, user_id=owner2.id, member_role="owner"),
        ]
    )

    # 3. Categories
    cat_specs = [
        ("Groceries & Staples", "Rice, wheat flour, cooking oil, dals, and kitchen basics", "basket", 1),
        ("Dairy & Bakery", "Fresh milk, butter, curd, and everyday breakfast packs", "cup", 2),
        ("Beverages & Snacks", "Tea, coffee, biscuits, and pantry refreshments", "tag", 3),
        ("Household & Cleaning", "Detergents, dishwash gels, and surface cleaners", "spray", 4),
        ("Personal Care", "Soaps, oral care, and daily bath essentials", "spark", 5),
        ("Electronics & Utilities", "LED bulbs, batteries, and home electricals", "bulb", 6),
    ]
    cats = {}
    for cname, desc, icon, order in cat_specs:
        c = Category(
            name=cname,
            slug=slugify(cname),
            description=desc,
            icon_name=icon,
            display_order=order,
        )
        db.session.add(c)
        cats[cname] = c
    db.session.flush()

    # 4. Products & Exact Variants
    def add_prod(name, brand, cat_name, desc, sku, variants_spec):
        p = Product(
            name=name,
            brand=brand,
            slug=slugify(f"{brand}-{name}"),
            category_id=cats[cat_name].id,
            description=desc,
            sku_code=sku,
            created_by_id=admin.id,
        )
        db.session.add(p)
        db.session.flush()
        v_objs = []
        for vname, qty, unit, pack, mrp in variants_spec:
            v = ProductVariant(
                product_id=p.id,
                variant_name=vname,
                quantity_value=qty,
                unit=unit,
                packaging_type=pack,
                mrp=mrp,
            )
            v.sync_normalized_quantity()
            db.session.add(v)
            v_objs.append(v)
        db.session.flush()
        return p, v_objs

    _, rice_vars = add_prod(
        "Sona Masoori Rice",
        "Royal Harvest",
        "Groceries & Staples",
        "Aged medium-grain Sona Masoori rice ideal for everyday meals.",
        "GR-RICE-SM",
        [
            ("1 kg Pouch", 1.0, "kg", "Pouch", 74.0),
            ("5 kg Bag", 5.0, "kg", "Bag", 345.0),
        ],
    )
    _, basmati_vars = add_prod(
        "Classic Basmati Rice",
        "India Gate",
        "Groceries & Staples",
        "Long-grain aged basmati rice for pulao and biryani.",
        "GR-RICE-BG",
        [
            ("1 kg Pouch", 1.0, "kg", "Pouch", 145.0),
            ("5 kg Bag", 5.0, "kg", "Bag", 690.0),
        ],
    )
    _, atta_vars = add_prod(
        "Shudh Chakki Whole Wheat Atta",
        "Aashirvaad",
        "Groceries & Staples",
        "100% whole wheat stone-ground flour for soft rotis.",
        "GR-ATTA-5K",
        [
            ("5 kg Bag", 5.0, "kg", "Bag", 275.0),
            ("10 kg Bag", 10.0, "kg", "Bag", 520.0),
        ],
    )
    _, oil_vars = add_prod(
        "Sunlite Refined Sunflower Oil",
        "Fortune",
        "Groceries & Staples",
        "Light refined sunflower cooking oil fortified with vitamins.",
        "GR-OIL-1L",
        [
            ("1 L Pouch", 1.0, "l", "Pouch", 155.0),
            ("5 L Jar", 5.0, "l", "Jar", 760.0),
        ],
    )
    _, dal_vars = add_prod(
        "Unpolished Toor Dal",
        "Tata Sampann",
        "Groceries & Staples",
        "High-protein unpolished yellow pigeon peas.",
        "GR-DAL-1K",
        [("1 kg Pack", 1.0, "kg", "Pouch", 192.0)],
    )
    _, salt_vars = add_prod(
        "Vacuum Evaporated Salt",
        "Tata Salt",
        "Groceries & Staples",
        "Iodised everyday cooking salt.",
        "GR-SALT-1K",
        [("1 kg Pack", 1.0, "kg", "Pouch", 28.0)],
    )
    _, milk_vars = add_prod(
        "Taaza Toned Milk",
        "Amul",
        "Dairy & Bakery",
        "Fresh homogenized toned milk.",
        "DB-MILK-500",
        [
            ("500 ml Pouch", 500.0, "ml", "Pouch", 28.0),
            ("1 L Carton", 1.0, "l", "Box", 72.0),
        ],
    )
    _, butter_vars = add_prod(
        "Pasteurised Table Butter",
        "Amul",
        "Dairy & Bakery",
        "Classic salted dairy butter.",
        "DB-BUTTER",
        [
            ("100 g Pack", 100.0, "g", "Box", 60.0),
            ("500 g Pack", 500.0, "g", "Box", 285.0),
        ],
    )
    _, tea_vars = add_prod(
        "Gold Assam Leaf Tea",
        "Tata Tea",
        "Beverages & Snacks",
        "Rich Assam CTC blend with 15% gently rolled long leaves.",
        "BV-TEA-250",
        [
            ("250 g Pack", 250.0, "g", "Pouch", 165.0),
            ("500 g Box", 500.0, "g", "Box", 320.0),
        ],
    )
    _, surf_vars = add_prod(
        "Easy Wash Detergent Powder",
        "Surf Excel",
        "Household & Cleaning",
        "Everyday stain-removal laundry powder.",
        "HH-SURF-1K",
        [("1 kg Pack", 1.0, "kg", "Pouch", 145.0)],
    )
    _, vim_vars = add_prod(
        "Lemon Dishwash Gel",
        "Vim",
        "Household & Cleaning",
        "Concentrated grease-cutting lemon dishwash liquid.",
        "HH-VIM-500",
        [("500 ml Bottle", 500.0, "ml", "Bottle", 118.0)],
    )
    _, soap_vars = add_prod(
        "Total 10 Bathing Soap (4-Pack)",
        "Lifebuoy",
        "Personal Care",
        "Family multipack of 4 x 125 g bathing bars.",
        "PC-SOAP-4P",
        [("4 x 125 g Pack", 500.0, "g", "Pack", 156.0)],
    )
    _, bulb_vars = add_prod(
        "Stellar Bright 9W Cool Daylight LED Bulb",
        "Philips",
        "Electronics & Utilities",
        "Energy-saving 9W B22 LED home bulb.",
        "EL-BULB-9W",
        [
            ("Pack of 1", 1.0, "piece", "Box", 125.0),
            ("Pack of 2", 2.0, "piece", "Pack", 235.0),
        ],
    )
    _, battery_vars = add_prod(
        "Ultra Alkaline AA Batteries",
        "Duracell",
        "Electronics & Utilities",
        "Long-lasting AA cells for remotes, clocks, and toys.",
        "EL-BAT-AA4",
        [("Pack of 4", 4.0, "piece", "Pack", 180.0)],
    )

    # 5. Helper to add ShopProduct + multi-point PriceHistory
    def seed_listing(shop, variant, price_timeline, in_stock=True, source="shop_owner"):
        # price_timeline is list of (days_ago, price, note)
        ordered = sorted(price_timeline, key=lambda x: -x[0])  # oldest first
        prev_p = None
        for idx, (days_ago, p_val, note) in enumerate(ordered):
            ts = now - timedelta(days=days_ago, hours=(idx % 4) + 1)
            delta = round(p_val - prev_p, 2) if prev_p is not None else 0.0
            pct = round((delta / prev_p) * 100.0, 2) if prev_p else 0.0
            db.session.add(
                PriceHistory(
                    shop_id=shop.id,
                    variant_id=variant.id,
                    price=p_val,
                    previous_price=prev_p,
                    price_change=delta,
                    change_percent=pct,
                    source=source,
                    recorded_by_id=shop.owner_id,
                    note=note,
                    recorded_at=ts,
                )
            )
            prev_p = p_val

        latest_days, latest_price, latest_note = ordered[-1]
        sp = ShopProduct(
            shop_id=shop.id,
            variant_id=variant.id,
            current_price=latest_price,
            in_stock=in_stock,
            price_source=source,
            verification_status="verified",
            last_updated_at=now - timedelta(days=latest_days, hours=2),
            updated_by_id=shop.owner_id,
            notes=latest_note,
        )
        db.session.add(sp)
        return sp

    # Rice 1kg (exact prompt example: 65, 60, 68 + stale example!)
    rice_1kg = rice_vars[0]
    rice_5kg = rice_vars[1]
    seed_listing(shop_lakshmi, rice_1kg, [(22, 68.0, "Opening rate"), (9, 66.0, "Supplier drop"), (0, 65.0, "Updated today")])
    seed_listing(shop_annapurna, rice_1kg, [(24, 64.0, "Monthly stock"), (10, 62.0, "New harvest batch"), (1, 60.0, "Best neighborhood price")])
    seed_listing(shop_freshbasket, rice_1kg, [(20, 70.0, "MRP shelf"), (8, 69.0, "Weekend rate"), (0, 68.0, "Standard shelf tag")])
    seed_listing(shop_balaji, rice_1kg, [(18, 66.0, "Standard rate"), (2, 63.0, "Fresh morning arrival")])
    # Stale >7 days so Rule D demonstrates excluding stale tags from Cheapest Price!
    seed_listing(shop_greenleaf, rice_1kg, [(11, 57.0, "Old promotional tag (needs verification)")])

    # Rice 5kg
    seed_listing(shop_annapurna, rice_5kg, [(15, 305.0, "Standard bag"), (1, 290.0, "Bulk sack offer")])
    seed_listing(shop_lakshmi, rice_5kg, [(14, 315.0, "Opening rate"), (2, 310.0, "Updated rate")])
    seed_listing(shop_freshbasket, rice_5kg, [(12, 325.0, "MRP"), (0, 318.0, "Aisle discount")])

    # Basmati 1kg & 5kg
    seed_listing(shop_lakshmi, basmati_vars[0], [(14, 136.0, "Initial"), (1, 132.0, "Fresh stock")])
    seed_listing(shop_freshbasket, basmati_vars[0], [(10, 140.0, "MRP"), (0, 138.0, "Shelf price")])
    seed_listing(shop_balaji, basmati_vars[0], [(12, 134.0, "Opening"), (4, 129.0, "Needs confirmation soon")])
    seed_listing(shop_annapurna, basmati_vars[1], [(16, 650.0, "Sack"), (1, 625.0, "Wholesale pass-on")])

    # Atta 5kg & 10kg
    seed_listing(shop_annapurna, atta_vars[0], [(20, 255.0, "Initial"), (8, 248.0, "Drop"), (1, 242.0, "Lowest 5kg pack")])
    seed_listing(shop_lakshmi, atta_vars[0], [(18, 260.0, "Initial"), (2, 252.0, "Updated rate")])
    seed_listing(shop_freshbasket, atta_vars[0], [(15, 268.0, "Standard"), (0, 262.0, "Weekend tag")])
    seed_listing(shop_balaji, atta_vars[1], [(14, 495.0, "Opening"), (2, 478.0, "10kg value bag")])

    # Sunflower Oil 1L & 5L
    seed_listing(shop_lakshmi, oil_vars[0], [(25, 146.0, "Prev month"), (12, 142.0, "Rate dip"), (0, 136.0, "Refined pouch")])
    seed_listing(shop_annapurna, oil_vars[0], [(21, 144.0, "Prev"), (1, 134.0, "Today's carton rate")])
    seed_listing(shop_freshbasket, oil_vars[0], [(19, 150.0, "Shelf"), (5, 145.0, "Mid-week check")])
    seed_listing(shop_balaji, oil_vars[1], [(14, 710.0, "5L jar"), (1, 685.0, "Family pack offer")])

    # Toor Dal & Salt
    seed_listing(shop_annapurna, dal_vars[0], [(18, 178.0, "Opening"), (2, 168.0, "Fresh crop arrival")])
    seed_listing(shop_lakshmi, dal_vars[0], [(15, 180.0, "Standard"), (0, 174.0, "Updated today")])
    seed_listing(shop_freshbasket, dal_vars[0], [(10, 186.0, "MRP"), (1, 182.0, "Shelf rate")])
    seed_listing(shop_lakshmi, salt_vars[0], [(6, 26.0, "Standard"), (0, 25.0, "Updated today")])
    seed_listing(shop_freshbasket, salt_vars[0], [(5, 28.0, "MRP"), (1, 27.0, "Shelf tag")])

    # Milk & Butter
    seed_listing(shop_greenleaf, milk_vars[0], [(7, 27.0, "Morning dairy"), (0, 26.0, "Fresh morning crate")])
    seed_listing(shop_lakshmi, milk_vars[0], [(5, 27.0, "Daily milk"), (0, 27.0, "Morning delivery")])
    seed_listing(shop_freshbasket, milk_vars[1], [(8, 70.0, "Tetrapack"), (1, 68.0, "Chiller aisle")])
    seed_listing(shop_freshbasket, butter_vars[0], [(10, 58.0, "Chiller"), (0, 56.0, "Dairy shelf")])
    seed_listing(shop_balaji, butter_vars[0], [(12, 59.0, "Standard"), (2, 57.0, "Counter fridge")])

    # Tea, Surf, Vim, Soap
    seed_listing(shop_lakshmi, tea_vars[0], [(15, 154.0, "Opening"), (1, 148.0, "Fresh batch")])
    seed_listing(shop_freshbasket, tea_vars[0], [(12, 160.0, "MRP"), (0, 156.0, "Beverage aisle")])
    seed_listing(shop_annapurna, surf_vars[0], [(16, 135.0, "Initial"), (1, 128.0, "Laundry value rate")])
    seed_listing(shop_freshbasket, surf_vars[0], [(14, 142.0, "Standard"), (0, 138.0, "Shelf rate")])
    seed_listing(shop_balaji, vim_vars[0], [(10, 112.0, "Standard"), (2, 106.0, "Bottle rate")])
    seed_listing(shop_lakshmi, vim_vars[0], [(11, 114.0, "Opening"), (5, 110.0, "Needs confirmation")])
    seed_listing(shop_freshbasket, soap_vars[0], [(12, 148.0, "Multipack"), (1, 142.0, "Offer pack")])

    # Electronics & Utilities
    seed_listing(shop_freshbasket, bulb_vars[0], [(15, 115.0, "Hardware rack"), (2, 108.0, "9W LED")])
    seed_listing(shop_balaji, bulb_vars[0], [(12, 112.0, "Counter"), (1, 104.0, "Utility shelf")])
    seed_listing(shop_freshbasket, battery_vars[0], [(10, 165.0, "Checkout rack"), (1, 158.0, "4-cell blister")])

    db.session.flush()

    # 6. Community Price Reports (kept separate from verified ShopProduct!)
    rep1 = PriceReport(
        shop_id=shop_lakshmi.id,
        variant_id=rice_1kg.id,
        reporter_id=customer1.id,
        reported_price=62.0,
        listed_price_at_report=65.0,
        observed_date=now - timedelta(hours=5),
        notes="Spotted a handwritten ₹62/kg board near the grain sacks this morning.",
        status="confirmed",
        confirm_count=3,
        flag_count=0,
    )
    rep2 = PriceReport(
        shop_id=shop_freshbasket.id,
        variant_id=oil_vars[0].id,
        reporter_id=customer2.id,
        reported_price=139.0,
        listed_price_at_report=145.0,
        observed_date=now - timedelta(days=1),
        notes="Weekend shelf tag showed ₹139 on Fortune 1L pouch.",
        status="pending",
        confirm_count=1,
        flag_count=0,
    )
    rep3 = PriceReport(
        shop_id=shop_greenleaf.id,
        variant_id=rice_1kg.id,
        reporter_id=customer2.id,
        reported_price=42.0,
        listed_price_at_report=57.0,
        observed_date=now - timedelta(days=2),
        notes="Unusually low rate reported — flagged by local shoppers as 500 g pack mistake.",
        status="flagged",
        confirm_count=0,
        flag_count=2,
    )
    rep4 = PriceReport(
        shop_id=shop_annapurna.id,
        variant_id=atta_vars[0].id,
        reporter_id=customer1.id,
        reported_price=242.0,
        listed_price_at_report=248.0,
        observed_date=now - timedelta(days=1),
        notes="Receipt confirmed ₹242 for 5 kg Aashirvaad pack.",
        status="approved",
        confirm_count=4,
        flag_count=0,
    )
    db.session.add_all([rep1, rep2, rep3, rep4])
    db.session.flush()

    db.session.add_all(
        [
            PriceVote(price_report_id=rep1.id, user_id=customer2.id, vote_type="confirm", comment="Saw the same board at 9 AM"),
            PriceVote(price_report_id=rep3.id, user_id=customer1.id, vote_type="flag", comment="Looks like 500g price, not 1kg"),
            PriceVerification(
                price_report_id=rep4.id,
                reviewer_id=admin.id,
                decision="approved",
                apply_to_shop_price=True,
                reason="Verified against receipt and shop rate.",
                verified_at=now - timedelta(hours=18),
            ),
        ]
    )

    # 7. Watchlist & Notifications & Activity Logs
    db.session.add_all(
        [
            Watchlist(
                user_id=customer1.id,
                variant_id=rice_1kg.id,
                target_price=62.0,
                notify_on_drop=True,
                notes="Weekly staple",
            ),
            Watchlist(
                user_id=customer1.id,
                variant_id=oil_vars[0].id,
                target_price=135.0,
                notify_on_drop=True,
                notes="Watch for sub-135 drop",
            ),
            Notification(
                user_id=customer1.id,
                title="Price drop alert: Fortune Sunlite Sunflower Oil – 1 L Pouch",
                message="Annapurna Kirana & Mart updated 1 L Pouch to ₹134.00 (below your ₹135.00 target).",
                notification_type="price_drop",
                link_url=f"/compare/{oil_vars[0].id}",
                is_read=False,
            ),
            Notification(
                user_id=customer1.id,
                title="Your price report was approved!",
                message="Your report for Aashirvaad Atta 5 kg Bag at Annapurna Kirana & Mart was verified.",
                notification_type="report_status",
                link_url=f"/price-reports/{rep4.id}",
                is_read=True,
            ),
            Notification(
                user_id=owner1.id,
                title="New community price report for Lakshmi Provision Store",
                message="A shopper reported Royal Harvest Sona Masoori Rice – 1 kg Pouch at ₹62.00.",
                notification_type="verification",
                link_url=f"/price-reports/{rep1.id}",
                is_read=False,
            ),
            Notification(
                user_id=admin.id,
                title="1 new shop awaiting verification",
                message="Kaveri Home & Hardware in JP Nagar requested listing approval.",
                notification_type="shop_status",
                link_url="/admin/shops",
                is_read=False,
            ),
            ActivityLog(
                user_id=admin.id,
                action="approve_report",
                entity_type="PriceReport",
                entity_id=rep4.id,
                details="Approved community report for Aashirvaad Atta 5 kg Bag at Annapurna Kirana & Mart",
                created_at=now - timedelta(hours=18),
            ),
            ActivityLog(
                user_id=owner1.id,
                action="update_shop_price",
                entity_type="ShopProduct",
                entity_id=1,
                details="Lakshmi Provision Store updated Royal Harvest Sona Masoori Rice 1 kg to ₹65.00",
                created_at=now - timedelta(hours=4),
            ),
        ]
    )

    db.session.commit()
