from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, BooleanField
from wtforms.validators import DataRequired, Email, EqualTo, Length, Regexp

class RegisterForm(FlaskForm):
    """Registration form."""
    username = StringField('Email',
                           validators=[
                               DataRequired(),
                               Email(),
                               Length(4, 64)
                           ])
    regx = r'^(?=.*[a-z])(?=.*[A-Z])(?=.*[0-9])(?=.*[!@#$%_&.])[A-Za-z0-9!@#$%_&.]{8,}$'
    mesg = 'Requires at least 8 characters, including upper/lowercase letter, number, and char like !@#$%_&.'
    password = PasswordField('Password',
                             validators=[
                                 DataRequired(),
                                 Length(min=8),
                                 Regexp(regx, message=mesg)
                             ])

    password_again = PasswordField('Password again',
                                   validators=[
                                       DataRequired(),
                                       EqualTo('password')
                                   ])
    submit = SubmitField('Register')


class LoginForm(FlaskForm):
    """Login form."""
    username = StringField('Username/Email',
                           validators=[DataRequired(), Length(4, 64)])
    password = PasswordField('Password', validators=[DataRequired()])
    token = StringField('Token')  # length 6 when used
    remember = BooleanField('Remember me')
    submit = SubmitField('Login')


class AccessTokenForm(FlaskForm):
    """Access Token Form."""
    s = "'Token String', validators=[DataRequired(), Length(15, 128)]"
    access_token = StringField(s)
    note = StringField('Note', validators=[Length(0, 128)])
    submit = SubmitField('Add', label='Add', value='Add')


class UserProfileForm(FlaskForm):
    """User Profile Form."""
    username = StringField('Username/E-mail', validators=[DataRequired(),
                           Length(5, 128)])
    recovery_email = StringField('Recovery E-mail',
                                 validators=[Length(0, 128)])
    phone = StringField('Phone Number', validators=[Length(0, 20)])
    otp_enabled = BooleanField('Two Factor Authentication(2FA) Enabled*')
    submit = SubmitField('Update')
