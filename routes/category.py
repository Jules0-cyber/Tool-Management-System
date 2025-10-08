from flask import Blueprint, render_template, request, redirect, url_for, flash
from database import db
from models import Category

category_bp = Blueprint('category', __name__)


@category_bp.route('/categories')
def list_categories():
    categories = Category.query.all()
    return render_template('categories/list.html', categories=categories)


@category_bp.route('/categories/create', methods=['GET', 'POST'])
def create_category():
    if request.method == 'POST':
        name = request.form['name']
        description = request.form.get('description')
        new_cat = Category(name=name, description=description)
        db.session.add(new_cat)
        db.session.commit()
        flash("Categoría creada correctamente.", "success")
        return redirect(url_for('category.list_categories'))
    return render_template('categories/create.html')


@category_bp.route('/categories/edit/<int:id>', methods=['GET', 'POST'])
def edit_category(id):
    cat = Category.query.get_or_404(id)
    if request.method == 'POST':
        cat.name = request.form['name']
        cat.description = request.form.get('description')
        db.session.commit()
        flash("Categoría modificada correctamente.", "success")
        return redirect(url_for('category.list_categories'))
    return render_template('categories/edit.html', category=cat)


@category_bp.route('/categories/delete/<int:id>', methods=['POST'])
def delete_category(id):
    category = Category.query.get_or_404(id)

    if category.tool_types and len(category.tool_types) > 0:
        flash("No se puede eliminar la categoría porque tiene herramientas asociadas.", "warning")
        return redirect(url_for('category.list_categories'))

    db.session.delete(category)
    db.session.commit()
    flash("Categoría eliminada correctamente.", "success")
    return redirect(url_for('category.list_categories'))
