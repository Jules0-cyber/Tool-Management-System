from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField
from wtforms.validators import DataRequired, Email, Optional


class LoginForm(FlaskForm):
    email = StringField("Correo", validators=[DataRequired(), Email()])
    password = PasswordField("Contraseña", validators=[Optional()])
    submit = SubmitField("Iniciar sesión")


class CreatePasswordForm(FlaskForm):
    password = PasswordField("Contraseña", validators=[DataRequired()])
    confirm = PasswordField("Contraseña ×2", validators=[DataRequired()])
    submit = SubmitField("Guardar contraseña")


class UserCreateForm(FlaskForm):
    name = StringField("Nombre", validators=[DataRequired()])
    email = StringField("Correo", validators=[DataRequired(), Email()])
    role = SelectField("Rol", choices=[
        ("almacenista", "Almacenista"),
        ("empleado", "Empleado")
    ], validators=[DataRequired()])
    submit = SubmitField("Crear usuario")
