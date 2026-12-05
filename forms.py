from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Email, Length

class RegisterForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired(), Length(max=120)])
    email = StringField('Email', validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    skills = StringField('Skills (comma separated)')
    submit = SubmitField('Register')

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')

class OpportunityForm(FlaskForm):
    title = StringField('Title', validators=[DataRequired(), Length(max=200)])
    company = StringField('Company', validators=[Length(max=150)])
    tags = StringField('Tags (comma separated)')
    description = TextAreaField('Description')
    submit = SubmitField('Save')

class CompetitionForm(FlaskForm):
    title = StringField('Title', validators=[DataRequired(), Length(max=200)])
    tags = StringField('Tags (comma separated)')
    summary = TextAreaField('Summary')
    submit = SubmitField('Create')
