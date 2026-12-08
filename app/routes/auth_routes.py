from urllib.parse import urlparse
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user
from sqlalchemy import or_

from extensions import db
from app.forms.auth_forms import (
    ForgotPasswordForm,
    LoginForm,
    RegisterForm,
    ShopRegisterForm,
)
from app.models.customer_profile import CustomerProfile
from app.models.user import User
from app.services.notification_service import create_notification, log_activity
from app.services.shop_service import create_shop
from app.utils.date_helpers import utcnow

auth_bp = Blueprint("auth", __name__)


def _redirect_target(default_endpoint="dashboard.index"):
    next_url = request.args.get("next")
    if next_url and not urlparse(next_url).netloc:
        return next_url
    return url_for(default_endpoint)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.index"))

    form = LoginForm()
    if form.validate_on_submit():
        ident = form.identifier.data.strip()
        user = User.query.filter(
            or_(User.email.ilike(ident), User.username.ilike(ident))
        ).first()
        if user and user.check_password(form.password.data):
            if not user.is_active:
                flash("This account has been deactivated by an administrator.", "danger")
                return render_template("auth/login.html", form=form)
            user.last_login_at = utcnow()
            log_activity(user.id, "login", "User", user.id, f"{user.username} signed in")
            db.session.commit()
            login_user(user, remember=form.remember_me.data)
            flash(f"Welcome back, {user.full_name}.", "success")
            return redirect(_redirect_target())
        flash("Invalid email/username or password. Please check and try again.", "danger")

    return render_template("auth/login.html", form=form)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.index"))

    form = RegisterForm()
    if form.validate_on_submit():
        if User.query.filter(User.email.ilike(form.email.data.strip())).first():
            flash("An account with this email already exists.", "warning")
            return render_template("auth/register.html", form=form)
        if User.query.filter(User.username.ilike(form.username.data.strip())).first():
            flash("That username is already taken. Please pick another.", "warning")
            return render_template("auth/register.html", form=form)

        user = User(
            full_name=form.full_name.data.strip(),
            username=form.username.data.strip().lower(),
            email=form.email.data.strip().lower(),
            phone=(form.phone.data or "").strip() or None,
            role="customer",
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.flush()

        profile = CustomerProfile(
            user_id=user.id,
            neighborhood=(form.neighborhood.data or "").strip() or "Indiranagar",
            city=(form.city.data or "").strip() or "Bengaluru",
        )
        db.session.add(profile)
        create_notification(
            user_id=user.id,
            title="Welcome to PricePulse",
            message="Search everyday products, compare verified shop prices, and report shelf updates.",
            notification_type="system",
            link_url=url_for("product.product_list"),
        )
        log_activity(user.id, "register_customer", "User", user.id, f"Registered {user.username}")
        db.session.commit()

        login_user(user)
        flash("Your customer account is ready! Start comparing local prices.", "success")
        return redirect(url_for("dashboard.customer_dashboard"))

    return render_template("auth/register.html", form=form)


@auth_bp.route("/register/shop-owner", methods=["GET", "POST"])
def shop_register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.index"))

    form = ShopRegisterForm()
    if form.validate_on_submit():
        if User.query.filter(User.email.ilike(form.email.data.strip())).first():
            flash("An account with this email already exists.", "warning")
            return render_template("auth/shop_register.html", form=form)
        if User.query.filter(User.username.ilike(form.username.data.strip())).first():
            flash("That username is already taken.", "warning")
            return render_template("auth/shop_register.html", form=form)

        user = User(
            full_name=form.full_name.data.strip(),
            username=form.username.data.strip().lower(),
            email=form.email.data.strip().lower(),
            phone=form.phone.data.strip(),
            role="shop_owner",
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.flush()

        profile = CustomerProfile(
            user_id=user.id,
            neighborhood=form.neighborhood.data.strip(),
            city=form.city.data.strip(),
            pincode=form.pincode.data.strip(),
        )
        db.session.add(profile)
        db.session.commit()

        shop = create_shop(
            {
                "name": form.shop_name.data,
                "shop_type": form.shop_type.data,
                "address_line": form.address_line.data,
                "neighborhood": form.neighborhood.data,
                "city": form.city.data,
                "pincode": form.pincode.data,
                "phone": form.phone.data,
                "email": form.email.data,
                "opening_hours": form.opening_hours.data,
            },
            owner_id=user.id,
            auto_approve=False,
        )

        # Notify admins of pending shop
        admins = User.query.filter_by(role="admin", is_active=True).all()
        for admin in admins:
            create_notification(
                user_id=admin.id,
                title=f"New shop pending approval: {shop.name}",
                message=f"{user.full_name} registered {shop.name} in {shop.neighborhood}.",
                notification_type="shop_status",
                link_url="/admin/shops",
            )
        db.session.commit()

        login_user(user)
        flash(
            f"Shop '{shop.name}' registered! It is pending admin approval; you can start preparing your catalog now.",
            "success",
        )
        return redirect(url_for("dashboard.shop_owner_dashboard"))

    return render_template("auth/shop_register.html", form=form)


@auth_bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    form = ForgotPasswordForm()
    if form.validate_on_submit():
        user = User.query.filter(User.email.ilike(form.email.data.strip())).first()
        if not user:
            flash("No account was found with that email address.", "warning")
            return render_template("auth/forgot_password.html", form=form)

        if form.new_password.data:
            user.set_password(form.new_password.data)
            log_activity(user.id, "password_reset", "User", user.id, "Password updated via recovery form")
            db.session.commit()
            flash("Password updated! You can now sign in with your new password.", "success")
            return redirect(url_for("auth.login"))
        flash("Account verified. Enter your new password below to complete reset.", "info")

    return render_template("auth/forgot_password.html", form=form)


@auth_bp.route("/logout", methods=["GET", "POST"])
@login_required
def logout():
    logout_user()
    flash("You have been signed out cleanly.", "info")
    return redirect(url_for("home.index"))
