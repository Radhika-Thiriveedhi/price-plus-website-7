from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField
from wtforms import FloatField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, Optional

from app.utils.constants import SHOP_TYPE_CHOICES


class ShopForm(FlaskForm):
    name = StringField("Shop Name", validators=[DataRequired(), Length(min=2, max=140)])
    shop_type = SelectField("Shop Type", choices=SHOP_TYPE_CHOICES, validators=[DataRequired()])
    description = TextAreaField("About This Shop", validators=[Optional(), Length(max=1200)])
    address_line = StringField("Street Address", validators=[DataRequired(), Length(min=4, max=255)])
    neighborhood = StringField("Neighborhood / Locality", validators=[DataRequired(), Length(min=2, max=120)])
    city = StringField("City", default="Bengaluru", validators=[DataRequired(), Length(max=80)])
    pincode = StringField("PIN / Postal Code", validators=[DataRequired(), Length(min=4, max=20)])
    phone = StringField("Contact Phone", validators=[DataRequired(), Length(min=7, max=32)])
    email = StringField("Shop Email", validators=[Optional(), Email(), Length(max=120)])
    opening_hours = StringField(
        "Opening Hours",
        default="7:30 AM – 9:30 PM",
        validators=[DataRequired(), Length(max=120)],
    )
    latitude = FloatField("Latitude (Optional)", validators=[Optional()])
    longitude = FloatField("Longitude (Optional)", validators=[Optional()])
    document = FileField(
        "Shop Registration / Accreditation Proof (Optional)",
        validators=[Optional(), FileAllowed(["png", "jpg", "jpeg", "pdf", "webp"], "Image or PDF only.")],
    )
    submit = SubmitField("Save Shop Details")
