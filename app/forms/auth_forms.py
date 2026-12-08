from flask_wtf import FlaskForm
from wtforms import BooleanField, PasswordField, SelectField, StringField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length, Optional

from app.utils.constants import SHOP_TYPE_CHOICES


class LoginForm(FlaskForm):
    identifier = StringField(
        "Email or Username",
        validators=[DataRequired(), Length(min=2, max=120)],
    )
    password = PasswordField("Password", validators=[DataRequired()])
    remember_me = BooleanField("Keep me signed in")
    submit = SubmitField("Sign In")


class RegisterForm(FlaskForm):
    full_name = StringField("Full Name", validators=[DataRequired(), Length(min=2, max=120)])
    username = StringField("Username", validators=[DataRequired(), Length(min=3, max=64)])
    email = StringField("Email Address", validators=[DataRequired(), Email(), Length(max=120)])
    phone = StringField("Phone Number", validators=[Optional(), Length(max=32)])
    neighborhood = StringField("Neighborhood / Area", validators=[Optional(), Length(max=120)])
    city = StringField("City", default="Bengaluru", validators=[Optional(), Length(max=80)])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=6, max=128)])
    confirm_password = PasswordField(
        "Confirm Password",
        validators=[DataRequired(), EqualTo("password", message="Passwords must match.")],
    )
    submit = SubmitField("Create Customer Account")


class ShopRegisterForm(FlaskForm):
    full_name = StringField("Owner Full Name", validators=[DataRequired(), Length(min=2, max=120)])
    username = StringField("Username", validators=[DataRequired(), Length(min=3, max=64)])
    email = StringField("Email Address", validators=[DataRequired(), Email(), Length(max=120)])
    phone = StringField("Owner Phone", validators=[DataRequired(), Length(min=7, max=32)])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=6, max=128)])
    confirm_password = PasswordField(
        "Confirm Password",
        validators=[DataRequired(), EqualTo("password", message="Passwords must match.")],
    )
    shop_name = StringField("Shop Name", validators=[DataRequired(), Length(min=2, max=140)])
    shop_type = SelectField("Shop Type", choices=SHOP_TYPE_CHOICES, validators=[DataRequired()])
    address_line = StringField("Street Address", validators=[DataRequired(), Length(min=4, max=255)])
    neighborhood = StringField("Neighborhood / Area", validators=[DataRequired(), Length(min=2, max=120)])
    city = StringField("City", default="Bengaluru", validators=[DataRequired(), Length(max=80)])
    pincode = StringField("PIN / Postal Code", validators=[DataRequired(), Length(min=4, max=20)])
    opening_hours = StringField(
        "Opening Hours",
        default="7:30 AM – 9:30 PM",
        validators=[DataRequired(), Length(max=120)],
    )
    submit = SubmitField("Register Shop Owner Account")


class ForgotPasswordForm(FlaskForm):
    email = StringField("Registered Email", validators=[DataRequired(), Email()])
    new_password = PasswordField("New Password", validators=[Optional(), Length(min=6, max=128)])
    confirm_password = PasswordField(
        "Confirm New Password",
        validators=[EqualTo("new_password", message="Passwords must match.")],
    )
    submit = SubmitField("Reset Password")
