from flask_wtf import FlaskForm
from wtforms import BooleanField, IntegerField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, NumberRange, Optional

from app.utils.constants import CATEGORY_ICON_CHOICES


class CategoryForm(FlaskForm):
    name = StringField("Category Name", validators=[DataRequired(), Length(min=2, max=80)])
    description = TextAreaField("Description", validators=[Optional(), Length(max=255)])
    icon_name = SelectField("Category Icon", choices=CATEGORY_ICON_CHOICES, default="basket")
    display_order = IntegerField(
        "Display Order",
        default=10,
        validators=[Optional(), NumberRange(min=1, max=999)],
    )
    is_active = BooleanField("Active", default=True)
    submit = SubmitField("Save Category")
