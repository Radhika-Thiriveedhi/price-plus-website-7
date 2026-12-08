from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField
from wtforms import FloatField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, NumberRange, Optional

from app.utils.constants import PACKAGING_CHOICES, UNIT_CHOICES


class ProductForm(FlaskForm):
    name = StringField("Product Name", validators=[DataRequired(), Length(min=2, max=160)])
    brand = StringField("Brand", validators=[DataRequired(), Length(min=1, max=100)])
    category_id = SelectField("Category", coerce=int, validators=[DataRequired()])
    sku_code = StringField("SKU / Barcode (Optional)", validators=[Optional(), Length(max=64)])
    description = TextAreaField("Product Description", validators=[Optional(), Length(max=1500)])
    image = FileField(
        "Product Image",
        validators=[Optional(), FileAllowed(["png", "jpg", "jpeg", "webp", "gif"], "Images only.")],
    )

    # Primary variant fields (required when adding a product; optional on edit)
    variant_name = StringField("Variant Label (e.g. 1 kg Pouch)", validators=[Optional(), Length(max=100)])
    quantity_value = FloatField(
        "Quantity Value",
        default=1.0,
        validators=[Optional(), NumberRange(min=0.01, max=100000)],
    )
    unit = SelectField("Unit", choices=UNIT_CHOICES, default="kg", validators=[Optional()])
    packaging_type = SelectField(
        "Packaging", choices=PACKAGING_CHOICES, default="Pouch", validators=[Optional()]
    )
    mrp = FloatField("MRP (Optional)", validators=[Optional(), NumberRange(min=0.01, max=1000000)])
    submit = SubmitField("Save Product")


class ProductVariantForm(FlaskForm):
    variant_name = StringField("Variant Name", validators=[DataRequired(), Length(min=2, max=100)])
    quantity_value = FloatField(
        "Quantity", validators=[DataRequired(), NumberRange(min=0.01, max=100000)]
    )
    unit = SelectField("Unit", choices=UNIT_CHOICES, validators=[DataRequired()])
    packaging_type = SelectField("Packaging", choices=PACKAGING_CHOICES, validators=[DataRequired()])
    barcode = StringField("Barcode (Optional)", validators=[Optional(), Length(max=64)])
    mrp = FloatField("MRP (Optional)", validators=[Optional(), NumberRange(min=0.01, max=1000000)])
    submit = SubmitField("Add Variant")
