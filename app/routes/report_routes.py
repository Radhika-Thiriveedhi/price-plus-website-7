from flask import Blueprint, current_app, jsonify, render_template, send_file

from app.services.report_service import (
    export_shop_performance_csv,
    get_category_distribution,
    get_platform_overview_metrics,
    get_price_analysis_data,
    get_product_trends_data,
    get_shop_performance_data,
)

report_bp = Blueprint("report", __name__, url_prefix="/reports")


@report_bp.route("/")
def reports_dashboard():
    metrics = get_platform_overview_metrics()
    category_dist = get_category_distribution()
    top_analysis = get_price_analysis_data()[:6]
    top_shops = get_shop_performance_data()[:6]
    return render_template(
        "reports/reports_dashboard.html",
        metrics=metrics,
        category_dist=category_dist,
        top_analysis=top_analysis,
        top_shops=top_shops,
    )


@report_bp.route("/price-analysis")
def price_analysis():
    rows = get_price_analysis_data()
    return render_template("reports/price_analysis.html", rows=rows)


@report_bp.route("/shop-performance")
def shop_performance():
    rows = get_shop_performance_data()
    return render_template("reports/shop_performance.html", rows=rows)


@report_bp.route("/shop-performance/export")
def export_shop_performance():
    filepath, filename = export_shop_performance_csv(current_app.config["EXPORT_ROOT"])
    return send_file(filepath, as_attachment=True, download_name=filename)


@report_bp.route("/product-trends")
def product_trends():
    trends = get_product_trends_data()
    return render_template("reports/product_trends.html", trends=trends)



@report_bp.route("/api/summary")
def reports_summary_api():
    return jsonify(
        {
            "metrics": get_platform_overview_metrics(),
            "categories": get_category_distribution(),
            "top_spreads": [
                {
                    "variant": r["variant"].full_label,
                    "spread": r["spread"],
                    "spread_pct": r["spread_pct"],
                    "lowest_shop": r["lowest_shop"],
                }
                for r in get_price_analysis_data()[:10]
            ],
        }
    )
