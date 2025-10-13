from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from database import db
from models import Category, Movement
from utils import role_required, password_required

category_bp = Blueprint('category', __name__, url_prefix='/categories', template_folder='templates')


@category_bp.route('/')
@login_required
@password_required
def list_categories():
    categories = Category.query.all()
    return render_template('category/index.html', categories=categories, role=current_user.role)


@category_bp.route('/create', methods=['POST'])
@login_required
@password_required
@role_required('admin', 'almacenista')
def create_category():
    name = request.form.get('name')
    description = request.form.get('description') or ''

    if not name:
        flash("Debe indicar un nombre para la categoría.", "warning")
        return redirect(url_for('category.list_categories'))

    if Category.query.filter_by(name=name).first():
        flash("Ya existe una categoría con ese nombre.", "danger")
        return redirect(url_for('category.list_categories'))

    cat = Category(name=name, description=description)
    db.session.add(cat)
    db.session.commit()

    db.session.add(Movement(
        action="creación categoría",
        description=f"'{name}' creada por {current_user.name}",
        user_id=current_user.id
    ))
    db.session.commit()

    flash("Categoría creada correctamente.", "success")
    return redirect(url_for('category.list_categories'))


@category_bp.route('/<int:cat_id>/edit', methods=['POST'])
@login_required
@password_required
@role_required('admin', 'almacenista')
def edit_category(cat_id):
    cat = Category.query.get_or_404(cat_id)
    cat.name = request.form.get('name')
    cat.description = request.form.get('description') or ''
    db.session.commit()

    db.session.add(Movement(
        action="edición categoría",
        description=f"'{cat.name}' editada por {current_user.name}",
        user_id=current_user.id
    ))
    db.session.commit()

    flash("Categoría actualizada correctamente.", "success")
    return redirect(url_for('category.list_categories'))


@category_bp.route('/<int:cat_id>/delete', methods=['POST'])
@login_required
@password_required
@role_required('admin', 'almacenista')
def delete_category(cat_id):
    cat = Category.query.get_or_404(cat_id)
    db.session.delete(cat)
    db.session.commit()

    db.session.add(Movement(
        action="eliminación categoría",
        description=f"'{cat.name}' eliminada por {current_user.name}",
        user_id=current_user.id
    ))
    db.session.commit()

    flash("Categoría eliminada correctamente.", "success")
    return redirect(url_for('category.list_categories'))
