from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SelectField, SubmitField, BooleanField
from wtforms.validators import DataRequired, Email, Length, Optional, EqualTo


ROLE_CHOICES = [
    ("org_admin", "Org Admin"),
    ("sales_manager", "Sales Manager"),
    ("sales_agent", "Sales Agent"),
]


class UserCreateForm(FlaskForm):
    first_name = StringField("First Name", validators=[DataRequired(), Length(1, 100)])
    last_name = StringField("Last Name", validators=[DataRequired(), Length(1, 100)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(1, 200)])
    phone = StringField("Phone", validators=[Optional(), Length(max=50)])
    password = PasswordField("Password", validators=[DataRequired(), Length(8, 128)])
    confirm_password = PasswordField("Confirm Password", validators=[DataRequired(), EqualTo("password")])
    role = SelectField("Role", choices=ROLE_CHOICES)
    submit = SubmitField("Create User")


class UserEditForm(FlaskForm):
    first_name = StringField("First Name", validators=[DataRequired(), Length(1, 100)])
    last_name = StringField("Last Name", validators=[DataRequired(), Length(1, 100)])
    phone = StringField("Phone", validators=[Optional(), Length(max=50)])
    role = SelectField("Role", choices=ROLE_CHOICES)
    is_active = BooleanField("Active")
    submit = SubmitField("Save Changes")
