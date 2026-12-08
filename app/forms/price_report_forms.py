from datetime import date
from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField
from wtforms import DateField, FloatField, SelectField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, NumberRange, Optional


class PriceReportForm(FlaskForm):
    shop_id = SelectField("Shop", coerce=int, validators=[DataRequired()])
    variant_id = SelectField("Product & Exact Variant", coerce=int, validators=[DataRequired()])
    reported_price = FloatField(
        "Observed Price",
        validators=[DataRequired(), NumberRange(min=0.5, max=1000000)],
    )
    observed_date = DateField(
        "Date Observed",
        default=date.today,
        validators=[DataRequired()],
    )
    evidence_image = FileField(
        "Bill or Shelf Price Photo (Optional)",
        validators=[
            Optional(),
            FileAllowed(["png", "jpg", "jpeg", "webp", "gif"], "Image files only."),
        ],
    )
    notes = TextAreaField(
        "Observation Notes (e.g., shelf tag, discount, aisle)",
        validators=[Optional(), Length(max=600)],
    )
    submit = SubmitField("Submit Price Report")
