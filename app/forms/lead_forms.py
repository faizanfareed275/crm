from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, TextAreaField, SubmitField, DecimalField
from wtforms.validators import DataRequired, Email, Length, Optional


class LeadForm(FlaskForm):
    first_name = StringField("First Name", validators=[DataRequired(), Length(1, 100)])
    last_name = StringField("Last Name", validators=[DataRequired(), Length(1, 100)])
    email = StringField("Email", validators=[Optional(), Email(), Length(max=200)])
    phone = StringField("Phone", validators=[Optional(), Length(max=50)])
    company = StringField("Company", validators=[Optional(), Length(max=200)])
    job_title = StringField("Job Title", validators=[Optional(), Length(max=200)])
    source = SelectField("Source", choices=[
        ("website", "Website"), ("referral", "Referral"), ("social_media", "Social Media"),
        ("email_campaign", "Email Campaign"), ("cold_call", "Cold Call"),
        ("event", "Event"), ("advertisement", "Advertisement"), ("other", "Other"),
    ])
    status = SelectField("Status", choices=[
        ("new", "New"), ("contacted", "Contacted"), ("qualified", "Qualified"),
        ("unqualified", "Unqualified"), ("converted", "Converted"),
    ])
    assigned_to_id = SelectField("Assign To", coerce=int, validators=[Optional()])
    estimated_value = DecimalField("Estimated Value ($)", validators=[Optional()], places=2)
    notes = TextAreaField("Notes", validators=[Optional(), Length(max=2000)])
    submit = SubmitField("Save Lead")
