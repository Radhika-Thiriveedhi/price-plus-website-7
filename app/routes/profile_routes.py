from flask import Blueprint, flash, redirect, render_template, url_for
from flask_login import current_user, login_required

from extensions import db
from app.forms.profile_forms import ProfileForm
from app.models.customer_profile import CustomerProfile
from app.models.price_report import PriceReport
from app.services.notification_service import log_activity
from app.utils.validators import save_uploaded_file

profile_bp = Blueprint("profile", __name__, url_prefix="/profile")


@profile_bp.route("/")
@login_required
def view_profile():
    profile = current_user.customer_profile
    if not profile:
        profile = CustomerProfile(user_id=current_user.id)
        db.session.add(profile)
        db.session.commit()
    recent_reports = (
        PriceReport.query.filter_by(reporter_id=current_user.id)
        .order_by(PriceReport.created_at.desc())
        .limit(6)
        .all()
    )
    return render_template(
        "profile/profile.html",
        profile=profile,
        recent_reports=recent_reports,
    )


@profile_bp.route("/edit", methods=["GET", "POST"])
@login_required
def edit_profile():
    profile = current_user.customer_profile
    if not profile:
        profile = CustomerProfile(user_id=current_user.id)
        db.session.add(profile)
        db.session.commit()

    form = ProfileForm(obj=current_user)
    if form.validate_on_submit():
        current_user.full_name = form.full_name.data.strip()
        current_user.email = form.email.data.strip().lower()
        current_user.phone = (form.phone.data or "").strip() or None

        if form.avatar.data and getattr(form.avatar.data, "filename", None):
            saved = save_uploaded_file(form.avatar.data, "product_images", prefix="avatar")
            if saved:
                current_user.avatar_filename = saved

        profile.neighborhood = (form.neighborhood.data or "").strip() or None
        profile.city = (form.city.data or "").strip() or "Bengaluru"
        profile.pincode = (form.pincode.data or "").strip() or None
        profile.preferred_radius_km = form.preferred_radius_km.data or 5.0
        profile.preferred_currency = form.preferred_currency.data or "INR"
        profile.bio = (form.bio.data or "").strip() or None
        profile.notify_price_drops = bool(form.notify_price_drops.data)
        profile.notify_report_updates = bool(form.notify_report_updates.data)

        log_activity(current_user.id, "update_profile", "User", current_user.id, "Updated profile")
        db.session.commit()
        flash("Your profile and alert preferences were saved.", "success")
        return redirect(url_for("profile.view_profile"))

    # Pre-populate profile fields on GET
    form.neighborhood.data = profile.neighborhood
    form.city.data = profile.city
    form.pincode.data = profile.pincode
    form.preferred_radius_km.data = profile.preferred_radius_km
    form.preferred_currency.data = profile.preferred_currency
    form.bio.data = profile.bio
    form.notify_price_drops.data = profile.notify_price_drops
    form.notify_report_updates.data = profile.notify_report_updates
    return render_template("profile/edit_profile.html", form=form, profile=profile)
