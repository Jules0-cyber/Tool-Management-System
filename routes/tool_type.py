from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from database import db
from models import Category, ToolType, ToolUnit, Movement
from utils import role_required, password_required

tool_type_bp = Blueprint('tool_type', __name__, url_prefix='/tools', template_folder='templates')


@tool_type_bp.route('/')
@login_required
@password_required
def list_tools():
    tools = ToolType.query.all()
    categories = Category.query.all()

    if current_user.role == 'empleado':
        available = {
            tool.id: ToolUnit.query.filter_by(tool_type_id=tool.id, state='disponible').count()
            for tool in tools
        }
        return render_template('tool_type/inventory.html', tools=tools, available=available, role=current_user.role)

    return render_template('tool_type/index.html', tools=tools, categories=categories, role=current_user.role)


@tool_type_bp.route('/create', methods=['POST'])
@login_required
@password_required
@role_required('admin', 'almacenista')
def create_tool():
    code = request.form.get('code')
    name = request.form.get('name')
    description = request.form.get('description') or ''
    category_id = request.form.get('category_id')
    cuantity = request.form.get('cuantity', type=int)

    if not all([name, code, category_id]):
        flash("Todos los campos son obligatorios.", "warning")
        return redirect(url_for('tool_type.list_tools'))

    if ToolType.query.filter_by(code=code).first():
        flash("Ya existe una herramienta con ese código.", "danger")
        return redirect(url_for('tool_type.list_tools'))

    tool = ToolType(code=code, name=name, description=description, category_id=category_id)
    db.session.add(tool)
    db.session.commit()

    db.session.add(Movement(
        action="creación herramienta",
        description=f"'{name}' creada por {current_user.name}",
        user_id=current_user.id
    ))
    db.session.commit()
    
    if cuantity and cuantity > 0:
        created_units = []
        for _ in range(cuantity):
            unit = ToolUnit(tool_type_id=tool.id, state='disponible')
            db.session.add(unit)
            db.session.flush()
            created_units.append(unit)

            db.session.add(Movement(
                action="creación unidad",
                description=f"Unidad {unit.id} creada para herramienta '{tool.name}' por {current_user.name}",
                user_id=current_user.id,
                tool_unit_id=unit.id
            ))

        db.session.commit()

    flash("Herramienta creada correctamente.", "success")
    return redirect(url_for('tool_type.list_tools'))


@tool_type_bp.route('/<int:tool_id>/edit', methods=['POST'])
@login_required
@password_required
@role_required('admin', 'almacenista')
def edit_tool(tool_id):
    tool = ToolType.query.get_or_404(tool_id)
    tool.code = request.form.get('code')
    tool.name = request.form.get('name')
    tool.description = request.form.get('description') or ''
    tool.category_id = request.form.get('category_id')
    db.session.commit()

    db.session.add(Movement(
        action="edición herramienta",
        description=f"'{tool.name}' editada por {current_user.name}",
        user_id=current_user.id
    ))
    db.session.commit()

    flash("Herramienta actualizada correctamente.", "success")
    return redirect(url_for('tool_type.list_tools'))


@tool_type_bp.route('/<int:tool_id>/delete', methods=['POST'])
@login_required
@password_required
@role_required('admin', 'almacenista')
def delete_tool(tool_id):
    tool = ToolType.query.get_or_404(tool_id)
    
    units_in_use = ToolUnit.query.filter_by(
        tool_type_id=tool_id, 
        state='en uso'
    ).count()
    
    if units_in_use > 0:
        flash(f"No se puede eliminar '{tool.name}' porque tiene {units_in_use} unidad(es) en uso. Deben ser devueltas primero.", "danger")
        return redirect(url_for('tool_type.list_tools'))
    
    ToolUnit.query.filter_by(tool_type_id=tool_id).delete()
    
    db.session.add(Movement(
        action="eliminación herramienta",
        description=f"'{tool.name}' y todas sus unidades eliminadas por {current_user.name}",
        user_id=current_user.id
    ))
    
    db.session.delete(tool)
    db.session.commit()

    flash(f"Herramienta '{tool.name}' y todas sus unidades eliminadas correctamente.", "success")
    return redirect(url_for('tool_type.list_tools'))
