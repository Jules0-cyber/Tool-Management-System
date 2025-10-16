from flask import Blueprint, render_template, redirect, url_for, flash
from werkzeug.security import check_password_hash, generate_password_hash
from flask_login import login_user, logout_user, login_required, current_user, LoginManager

from database import db
from models import User
from utils import LoginForm, CreatePasswordForm

auth_bp = Blueprint('auth', __name__, template_folder='templates', url_prefix='')

login_manager = LoginManager()


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        pwd = form.password.data or ""

        user = User.query.filter_by(email=email).first()
        if not user:
            flash("Credenciales inválidas.", "danger")
            return redirect(url_for('auth.login'))

        if not user.password:
            if pwd == "":
                login_user(user)
                flash("Acceso temporal. Por favor crea tu contraseña.", "info")
                return redirect(url_for('auth.create_password'))
            else:
                flash("Credenciales inválidas.", "danger")
                return redirect(url_for('auth.login'))

        if check_password_hash(user.password, pwd):
            login_user(user)
            flash(f"Bienvenido, {user.name.split()[0]}", "success")
            return redirect(url_for('home.index'))
        else:
            flash("Credenciales inválidas.", "danger")
            return redirect(url_for('auth.login'))

    return render_template('auth/login.html', form=form)


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash("Sesión cerrada.", "success")
    return redirect(url_for('auth.login'))


@auth_bp.route('/create-password', methods=['GET', 'POST'])
@login_required
def create_password():
    form = CreatePasswordForm()

    if current_user.password:
        return redirect(url_for('home.index'))

    if form.validate_on_submit():
        p = form.password.data
        current_user.password = generate_password_hash(p)
        db.session.commit()
        flash("Contraseña creada correctamente.", "success")
        return redirect(url_for('home.index'))

    return render_template('auth/create_password.html', form=form)
