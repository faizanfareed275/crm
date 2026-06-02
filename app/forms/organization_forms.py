from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, SubmitField, BooleanField
from wtforms.validators import DataRequired, Length, Optional, URL, Email


class OrganizationForm(FlaskForm):
    name = StringField("Organization Name", validators=[DataRequired(), Length(1, 200)])
    email = StringField("Email", validators=[Optional(), Email()])
    phone = StringField("Phone", validators=[Optional(), Length(max=50)])
    address = StringField("Address", validators=[Optional(), Length(max=500)])
    website = StringField("Website", validators=[Optional(), Length(max=200)])
    industry = StringField("Industry", validators=[Optional(), Length(max=100)])
    plan = SelectField("Plan", choices=[("free", "Free"), ("starter", "Starter"), ("professional", "Professional"), ("enterprise", "Enterprise")])
    max_users = StringField("Max Users", validators=[Optional()])
    is_active = BooleanField("Active")
    submit = SubmitField("Save")
