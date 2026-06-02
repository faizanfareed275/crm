from flask_wtf import FlaskForm
from wtforms import TextAreaField, SubmitField
from wtforms.validators import DataRequired, Length


class NoteForm(FlaskForm):
    content = TextAreaField("Note", validators=[DataRequired(), Length(1, 5000)])
    submit = SubmitField("Add Note")
