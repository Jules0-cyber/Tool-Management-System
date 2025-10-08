from flask import Blueprint, render_template, request, redirect, url_for, flash
from database import db
from models import ToolType, Category, ToolUnit

tool_type_bp = Blueprint('tool_type', __name__)


@tool_type_bp.route('/tools')
def list_tools():
    tools = ToolType.query.all()
    return render_template('tools/list.html', tools=tools)


@tool_type_bp.route('/tools/create', methods=['GET', 'POST'])
def create_tool():
    categories = Category.query.all()

    if request.method == 'POST':
        code = request.form['code']
        name = request.form['name']
        description = request.form.get('description')
        category_id = int(request.form['category_id'])
        stock_max = int(request.form.get('stock_max', 0))

        new_tool = ToolType(
            code=code,
            name=name,
            description=description,
            category_id=category_id,
            stock_max=stock_max
        )
        db.session.add(new_tool)
        db.session.flush()

        for _ in range(stock_max):
            unit = ToolUnit(tool_type_id=new_tool.id, state="disponible")
            db.session.add(unit)

        db.session.commit()
        flash("Herramienta creada correctamente con sus unidades iniciales.", "success")
        return redirect(url_for('tool_type.list_tools'))

    return render_template('tools/create.html', categories=categories)


@tool_type_bp.route('/tools/edit/<int:id>', methods=['GET', 'POST'])
def edit_tool(id):
    tool = ToolType.query.get_or_404(id)
    categories = Category.query.all()

    if request.method == 'POST':
        tool.code = request.form['code']
        tool.name = request.form['name']
        tool.description = request.form.get('description')
        tool.category_id = int(request.form['category_id'])
        db.session.commit()
        flash("Herramienta modificada correctamente.", "success")
        return redirect(url_for('tool_type.list_tools'))

    return render_template('tools/edit.html', tool=tool, categories=categories)


@tool_type_bp.route('/tools/<int:id>/add_units', methods=['GET', 'POST'])
def add_units(id):
    tool = ToolType.query.get_or_404(id)

    if request.method == 'POST':
        quantity = int(request.form.get('quantity', 0))
        if quantity <= 0:
            flash("La cantidad debe ser mayor que cero.", "warning")
            return redirect(url_for('tool_type.add_units', id=id))

        for _ in range(quantity):
            unit = ToolUnit(tool_type_id=tool.id, state="disponible")
            db.session.add(unit)

        tool.stock_max += quantity
        db.session.commit()

        flash(f"Se añadieron {quantity} unidades a {tool.name}.", "success")
        return redirect(url_for('tool_type.list_tools'))

    return render_template('tools/add_units.html', tool=tool)


@tool_type_bp.route('/tools/delete/<int:id>', methods=['POST'])
def delete_tool(id):
    tool = ToolType.query.get_or_404(id)

    active_units = [u for u in tool.units if u.state != "disponible"]
    if active_units:
        flash("No se puede eliminar la herramienta porque tiene unidades no disponibles.", "warning")
        return redirect(url_for('tool_type.list_tools'))

    for unit in tool.units:
        db.session.delete(unit)

    db.session.delete(tool)
    db.session.commit()
    flash("Herramienta y unidades eliminadas correctamente.", "success")
    return redirect(url_for('tool_type.list_tools'))
