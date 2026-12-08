from app.routes.admin_routes import admin_bp
from app.routes.auth_routes import auth_bp
from app.routes.category_routes import category_bp
from app.routes.comparison_routes import comparison_bp
from app.routes.dashboard_routes import dashboard_bp
from app.routes.home_routes import home_bp
from app.routes.notification_routes import notification_bp
from app.routes.price_history_routes import price_history_bp
from app.routes.price_report_routes import price_report_bp
from app.routes.price_routes import price_bp
from app.routes.product_routes import product_bp
from app.routes.profile_routes import profile_bp
from app.routes.report_routes import report_bp
from app.routes.shop_product_routes import shop_product_bp
from app.routes.shop_routes import shop_bp
from app.routes.watchlist_routes import watchlist_bp

ALL_BLUEPRINTS = [
    home_bp,
    auth_bp,
    dashboard_bp,
    profile_bp,
    product_bp,
    category_bp,
    shop_bp,
    shop_product_bp,
    price_bp,
    comparison_bp,
    price_history_bp,
    price_report_bp,
    watchlist_bp,
    notification_bp,
    report_bp,
    admin_bp,
]
