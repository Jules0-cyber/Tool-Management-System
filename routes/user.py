from flask import Blueprint, flash, redirect, render_template, url_for
from flask_login import login_required

from database import db
from models import User
from utils import UserCreateForm, role_required

user_bp = Blueprint('user', __name__, template_folder='templates', url_prefix='/users')


@user_bp.route('')
@login_required
@role_required('admin')
def list_users():
    users = User.query.all()
    create_form = UserCreateForm()
    edit_form = UserCreateForm()
    return render_template('users/index.html', users=users, create_form=create_form, edit_form=edit_form)


@user_bp.route('/create', methods=['POST'])
@login_required
@role_required('admin')
def create_user():
    form = UserCreateForm()
    if form.validate_on_submit():
        name = form.name.data.strip()
        email = form.email.data.strip().lower()
        role = form.role.data

        existing = User.query.filter_by(email=email).first()
        if existing:
            flash("El correo ya está registrado.", "danger")
            return redirect(url_for('user.list_users'))

        new_user = User(name=name, email=email, role=role, password=None)
        db.session.add(new_user)
        db.session.commit()
        flash("Usuario creado correctamente.", "success")
        return redirect(url_for('user.list_users'))

    flash("Error al crear el usuario. Revisa los datos.", "danger")
    return redirect(url_for('user.list_users'))


@user_bp.route('/<int:id>/edit', methods=['POST'])
@login_required
@role_required('admin')
def edit_user(id):
    user = User.query.get_or_404(id)
    form = UserCreateForm()
    if form.validate_on_submit():
        name = form.name.data.strip()
        email = form.email.data.strip().lower()
        role = form.role.data

        other = User.query.filter(User.email == email, User.id != id).first()
        if other:
            flash("El correo ya está en uso por otro usuario.", "danger")
            return redirect(url_for('user.list_users'))

        user.name = name
        user.email = email
        user.role = role
        db.session.commit()
        flash("Usuario actualizado correctamente.", "success")
        return redirect(url_for('user.list_users'))

    flash("Error al actualizar el usuario.", "danger")
    return redirect(url_for('user.list_users'))


@user_bp.route('/<int:id>/delete', methods=['POST'])
@login_required
@role_required('admin')
def delete_user(id):
    user = User.query.get_or_404(id)
    db.session.delete(user)
    db.session.commit()
    flash("Usuario eliminado correctamente.", "success")
    return redirect(url_for('user.list_users'))
