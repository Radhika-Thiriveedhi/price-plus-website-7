import os
from flask import Flask, render_template

from config import config
from extensions import csrf, db, login_manager
from app.routes import ALL_BLUEPRINTS
from app.utils.currency import format_currency
from app.utils.date_helpers import format_relative_time, get_price_freshness


def create_app(config_name: str = "default") -> Flask:
    """Application factory for PricePulse."""
    flask_app = Flask(__name__, instance_relative_config=True)
    cfg = config.get(config_name, config["default"])
    flask_app.config.from_object(cfg)

    # Ensure instance, upload, and export directories exist
    os.makedirs(flask_app.instance_path, exist_ok=True)
    for folder in (
        flask_app.config["PRODUCT_IMAGE_FOLDER"],
        flask_app.config["PRICE_EVIDENCE_FOLDER"],
        flask_app.config["SHOP_DOCUMENT_FOLDER"],
        os.path.join(flask_app.config["EXPORT_ROOT"], "price_comparisons"),
        os.path.join(flask_app.config["EXPORT_ROOT"], "price_history"),
        os.path.join(flask_app.config["EXPORT_ROOT"], "shop_reports"),
    ):
        os.makedirs(folder, exist_ok=True)

    # Initialize extensions
    db.init_app(flask_app)
    login_manager.init_app(flask_app)
    csrf.init_app(flask_app)

    # Register blueprints
    for bp in ALL_BLUEPRINTS:
        flask_app.register_blueprint(bp)

    # Register Jinja template filters & globals
    flask_app.jinja_env.filters["currency"] = format_currency
    flask_app.jinja_env.filters["reltime"] = format_relative_time
    flask_app.jinja_env.globals["get_price_freshness"] = get_price_freshness

    @flask_app.context_processor
    def inject_nav_context():
        from app.models.category import Category
        from app.models.price_report import PriceReport
        from app.models.shop import Shop

        nav_categories = (
            Category.query.filter_by(is_active=True)
            .order_by(Category.display_order.asc())
            .limit(6)
            .all()
        )
        pending_queue_count = PriceReport.query.filter(
            PriceReport.status.in_(["pending", "confirmed", "flagged"])
        ).count()
        pending_shops_count = Shop.query.filter_by(verification_status="pending").count()
        return {
            "nav_categories": nav_categories,
            "pending_queue_count": pending_queue_count,
            "pending_shops_count": pending_shops_count,
        }

    # Error handlers
    @flask_app.errorhandler(403)
    def forbidden(_error):
        return render_template("errors/403.html"), 403

    @flask_app.errorhandler(404)
    def not_found(_error):
        return render_template("errors/404.html"), 404

    @flask_app.after_request
    def apply_security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault("Permissions-Policy", "geolocation=(), microphone=(), camera=()")
        response.headers.setdefault("Cross-Origin-Opener-Policy", "same-origin")
        return response

    @flask_app.errorhandler(500)
    def server_error(_error):
        db.session.rollback()
        return render_template("errors/500.html"), 500

    # Initialize tables & optional demo seed
    with flask_app.app_context():
        import app.models  # noqa: F401

        db.create_all()
        if flask_app.config.get("AUTO_SEED_DEMO_DATA", False):
            from app.seed import seed_demo_data

            seed_demo_data()

    return flask_app
