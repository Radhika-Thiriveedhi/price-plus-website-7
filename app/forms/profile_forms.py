from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField
from wtforms import BooleanField, FloatField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, NumberRange, Optional


class ProfileForm(FlaskForm):
    full_name = StringField("Full Name", validators=[DataRequired(), Length(min=2, max=120)])
    email = StringField("Email Address", validators=[DataRequired(), Email(), Length(max=120)])
    phone = StringField("Phone Number", validators=[Optional(), Length(max=32)])
    neighborhood = StringField("Neighborhood / Area", validators=[Optional(), Length(max=120)])
    city = StringField("City", validators=[Optional(), Length(max=80)])
    pincode = StringField("PIN Code", validators=[Optional(), Length(max=20)])
    preferred_radius_km = FloatField(
        "Preferred Radius (km)",
        default=5.0,
        validators=[Optional(), NumberRange(min=0.5, max=100)],
    )
    preferred_currency = SelectField(
        "Display Currency",
        choices=[("INR", "INR (₹)"), ("USD", "USD ($)"), ("EUR", "EUR (€)"), ("GBP", "GBP (£)")],
        default="INR",
    )
    bio = TextAreaField("Short Bio", validators=[Optional(), Length(max=320)])
    notify_price_drops = BooleanField("Notify me on watchlist price drops")
    notify_report_updates = BooleanField("Notify me when my price reports are reviewed")
    avatar = FileField(
        "Profile Photo",
        validators=[Optional(), FileAllowed(["png", "jpg", "jpeg", "webp"], "Images only.")],
    )
    submit = SubmitField("Save Profile")
