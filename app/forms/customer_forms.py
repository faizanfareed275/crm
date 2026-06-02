from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, TextAreaField, SubmitField, BooleanField
from wtforms.validators import DataRequired, Email, Length, Optional


class CustomerForm(FlaskForm):
    first_name = StringField("First Name", validators=[DataRequired(), Length(1, 100)])
    last_name = StringField("Last Name", validators=[DataRequired(), Length(1, 100)])
    email = StringField("Email", validators=[Optional(), Email(), Length(max=200)])
    phone = StringField("Phone", validators=[Optional(), Length(max=50)])
    company = StringField("Company", validators=[Optional(), Length(max=200)])
    job_title = StringField("Job Title", validators=[Optional(), Length(max=200)])
    address = TextAreaField("Address", validators=[Optional(), Length(max=500)])
    website = StringField("Website", validators=[Optional(), Length(max=200)])
    tags = StringField("Tags (comma separated)", validators=[Optional(), Length(max=500)])
    assigned_to_id = SelectField("Assign To", coerce=int, validators=[Optional()])
    is_active = BooleanField("Active")
    submit = SubmitField("Save Customer")
