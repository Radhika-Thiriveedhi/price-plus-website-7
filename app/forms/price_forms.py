from flask_wtf import FlaskForm
from wtforms import BooleanField, FloatField, SelectField, StringField, SubmitField
from wtforms.validators import DataRequired, Length, NumberRange, Optional


class ShopPriceForm(FlaskForm):
    shop_id = SelectField("Shop", coerce=int, validators=[DataRequired()])
    variant_id = SelectField("Product & Exact Variant", coerce=int, validators=[DataRequired()])
    current_price = FloatField(
        "Listed Price",
        validators=[DataRequired(), NumberRange(min=0.5, max=1000000)],
    )
    currency = SelectField(
        "Currency",
        choices=[("INR", "INR (₹)"), ("USD", "USD ($)"), ("EUR", "EUR (€)"), ("GBP", "GBP (£)")],
        default="INR",
    )
    in_stock = BooleanField("Currently in stock", default=True)
    notes = StringField("Shelf / Offer Note (Optional)", validators=[Optional(), Length(max=255)])
    submit = SubmitField("Save Verified Shop Price")
