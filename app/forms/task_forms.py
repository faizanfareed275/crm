from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, TextAreaField, SubmitField
from wtforms.fields import DateTimeLocalField
from wtforms.validators import DataRequired, Length, Optional


class TaskForm(FlaskForm):
    title = StringField("Task Title", validators=[DataRequired(), Length(1, 300)])
    description = TextAreaField("Description", validators=[Optional(), Length(max=2000)])
    assigned_to_id = SelectField("Assign To", coerce=int, validators=[Optional()])
    status = SelectField("Status", choices=[
        ("pending", "Pending"), ("in_progress", "In Progress"),
        ("completed", "Completed"), ("cancelled", "Cancelled"),
    ])
    priority = SelectField("Priority", choices=[
        ("low", "Low"), ("medium", "Medium"), ("high", "High"), ("urgent", "Urgent"),
    ])
    due_date = DateTimeLocalField("Due Date", format="%Y-%m-%dT%H:%M", validators=[Optional()])
    related_lead_id = SelectField("Related Lead", coerce=int, validators=[Optional()])
    related_customer_id = SelectField("Related Customer", coerce=int, validators=[Optional()])
    related_deal_id = SelectField("Related Deal", coerce=int, validators=[Optional()])
    submit = SubmitField("Save Task")
