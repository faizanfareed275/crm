from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, TextAreaField, SubmitField, IntegerField, DecimalField
from wtforms.fields import DateField
from wtforms.validators import DataRequired, Length, Optional, NumberRange


class DealForm(FlaskForm):
    title = StringField("Deal Title", validators=[DataRequired(), Length(1, 300)])
    customer_id = SelectField("Customer", coerce=int, validators=[DataRequired()])
    assigned_to_id = SelectField("Assign To", coerce=int, validators=[Optional()])
    stage = SelectField("Stage", choices=[
        ("prospecting", "Prospecting"), ("qualification", "Qualification"),
        ("proposal", "Proposal"), ("negotiation", "Negotiation"),
        ("closed_won", "Closed Won"), ("closed_lost", "Closed Lost"),
    ])
    value = DecimalField("Deal Value ($)", validators=[Optional()], places=2)
    probability = IntegerField("Probability (%)", validators=[Optional(), NumberRange(0, 100)], default=0)
    expected_close_date = DateField("Expected Close Date", validators=[Optional()])
    description = TextAreaField("Description", validators=[Optional(), Length(max=2000)])
    submit = SubmitField("Save Deal")
