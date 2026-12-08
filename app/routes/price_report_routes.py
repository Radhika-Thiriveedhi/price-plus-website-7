from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from extensions import db
from app.forms.price_report_forms import PriceReportForm
from app.models.price_report import PriceReport
from app.models.product import Product
from app.models.product_variant import ProductVariant
from app.models.shop import Shop
from app.services.verification_service import cast_vote, submit_price_report
from app.utils.date_helpers import get_price_freshness

price_report_bp = Blueprint("price_report", __name__, url_prefix="/price-reports")


@price_report_bp.route("/")
def report_list():
    status = request.args.get("status", "")
    q = PriceReport.query.order_by(PriceReport.created_at.desc())
    if status:
        q = q.filter(PriceReport.status == status)
    reports = [
        {"report": r, "freshness": get_price_freshness(r.observed_date)}
        for r in q.limit(60).all()
    ]
    return render_template(
        "price_reports/report_list.html",
        reports=reports,
        selected_status=status,
    )


@price_report_bp.route("/submit", methods=["GET", "POST"])
@login_required
def submit_report():
    form = PriceReportForm()
    shops = (
        Shop.query.filter_by(is_active=True, verification_status="approved")
        .order_by(Shop.name.asc())
        .all()
    )
    variants = (
        ProductVariant.query.join(Product, Product.id == ProductVariant.product_id)
        .filter(ProductVariant.is_active.is_(True), Product.is_active.is_(True))
        .order_by(Product.name.asc(), ProductVariant.normalized_base_qty.asc())
        .all()
    )
    form.shop_id.choices = [(s.id, f"{s.name} ({s.neighborhood})") for s in shops]
    form.variant_id.choices = [(v.id, v.full_label) for v in variants]

    if request.method == "GET":
        if request.args.get("shop_id", type=int):
            form.shop_id.data = request.args.get("shop_id", type=int)
        if request.args.get("variant_id", type=int):
            form.variant_id.data = request.args.get("variant_id", type=int)

    if form.validate_on_submit():
        try:
            report = submit_price_report(
                shop_id=form.shop_id.data,
                variant_id=form.variant_id.data,
                reporter_id=current_user.id,
                reported_price=form.reported_price.data,
                observed_date=form.observed_date.data,
                evidence_file=form.evidence_image.data,
                notes=form.notes.data,
            )
            flash(
                "Price report submitted! It is queued separately for community confirmation and verification without overwriting the shop's verified price.",
                "success",
            )
            return redirect(url_for("price_report.report_details", report_id=report.id))
        except ValueError as exc:
            flash(str(exc), "danger")

    return render_template("price_reports/submit_report.html", form=form)


@price_report_bp.route("/<int:report_id>")
def report_details(report_id: int):
    report = db.get_or_404(PriceReport, report_id)
    freshness = get_price_freshness(report.observed_date)
    user_vote = (
        report.user_vote(current_user.id) if current_user.is_authenticated else None
    )
    return render_template(
        "price_reports/report_details.html",
        report=report,
        freshness=freshness,
        user_vote=user_vote,
    )


@price_report_bp.route("/<int:report_id>/vote", methods=["POST"])
@login_required
def vote_report(report_id: int):
    vote_type = request.form.get("vote_type", "")
    comment = request.form.get("comment", "")
    try:
        cast_vote(report_id, current_user.id, vote_type, comment=comment)
        flash(
            "Thank you! Your confirmation vote helps keep neighborhood prices honest."
            if vote_type == "confirm"
            else "Report flagged for administrator verification.",
            "info",
        )
    except ValueError as exc:
        flash(str(exc), "warning")
    return redirect(url_for("price_report.report_details", report_id=report_id))


@price_report_bp.route("/my-reports")
@login_required
def my_reports():
    reports = (
        PriceReport.query.filter_by(reporter_id=current_user.id)
        .order_by(PriceReport.created_at.desc())
        .all()
    )
    annotated = [
        {"report": r, "freshness": get_price_freshness(r.observed_date)}
        for r in reports
    ]
    return render_template("price_reports/my_reports.html", reports=annotated)
