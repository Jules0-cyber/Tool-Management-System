from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from database import db
from models import ToolUnit, ToolType, Movement
from utils import password_required, role_required

tool_unit_bp = Blueprint('tool_unit', __name__)


@tool_unit_bp.route('/my')
@login_required
@password_required
@role_required('empleado')
def my_tools():
    units = ToolUnit.query.filter_by(assigned_to_id=current_user.id).all()
    return render_template('tool_unit/my_tools.html', units=units, role=current_user.role)



@tool_unit_bp.route('/units/<int:tool_type_id>')
@login_required
@password_required
def list_units(tool_type_id):
    tool_type = ToolType.query.get_or_404(tool_type_id)
    units = ToolUnit.query.filter_by(tool_type_id=tool_type.id).all()
    role = current_user.role
    return render_template('tool_unit/index.html', tool_type=tool_type, units=units, role=role)


@tool_unit_bp.route('/units/create/<int:tool_type_id>', methods=['POST'])
@login_required
@password_required
@role_required('admin', 'almacenista')
def create_unit(tool_type_id):
    tool_type = ToolType.query.get_or_404(tool_type_id)
    quantity = int(request.form.get('quantity', 1))

    created_units = []
    for _ in range(quantity):
        unit = ToolUnit(tool_type_id=tool_type.id, state='disponible')
        db.session.add(unit)
        created_units.append(unit)
    db.session.commit()

    for unit in created_units:
        db.session.add(Movement(
            tool_unit_id=unit.id,
            action=f'Se creó unidad de "{tool_type.name}" en estado disponible',
            user_id=current_user.id
        ))
    db.session.commit()

    flash(f'Se crearon {quantity} unidades disponibles de "{tool_type.name}".', 'success')
    return redirect(url_for('tool_unit.list_units', tool_type_id=tool_type.id))


@tool_unit_bp.route('/<int:unit_id>/report-damaged', methods=['POST'])
@login_required
@password_required
@role_required('empleado')
def report_damaged(unit_id):
    unit = ToolUnit.query.get_or_404(unit_id)
    if unit.assigned_to_id != current_user.id:
        flash("No puedes reportar esta herramienta.", "danger")
        return redirect(url_for('tool_unit.my_tools'))

    unit.state = 'dañada'
    unit.assigned_to_id = None
    
    db.session.add(Movement(
        action="reporte daño",
        description=f"{current_user.name} reportó la herramienta '{unit.type.name}' como dañada.",
        tool_unit_id=unit.id,
        user_id=current_user.id
    ))
    db.session.commit()
    flash("Herramienta reportada como dañada.", "warning")
    return redirect(url_for('tool_unit.my_tools'))

@tool_unit_bp.route('/<int:unit_id>/report-lost', methods=['POST'])
@login_required
@password_required
@role_required('empleado')
def report_lost(unit_id):
    unit = ToolUnit.query.get_or_404(unit_id)
    if unit.assigned_to_id != current_user.id:
        flash("No puedes reportar esta herramienta.", "danger")
        return redirect(url_for('tool_unit.my_tools'))

    unit.state = 'perdida/robada'
    unit.assigned_to_id = None
    
    db.session.add(Movement(
        action="reporte pérdida/robo",
        description=f"{current_user.name} reportó la herramienta '{unit.type.name}' como perdida o robada.",
        tool_unit_id=unit.id,
        user_id=current_user.id
    ))
    db.session.commit()
    flash("Herramienta reportada como perdida o robada.", "danger")
    return redirect(url_for('tool_unit.my_tools'))


@tool_unit_bp.route('/units/<int:unit_id>/update/<int:tool_type_id>', methods=['POST'])
@login_required
@password_required
@role_required('admin', 'almacenista')
def update_state(unit_id, tool_type_id):
    unit = ToolUnit.query.get_or_404(unit_id)
    new_state = request.form.get('state')
    prev_state = unit.state
    tool_type = ToolType.query.get_or_404(tool_type_id)

    was_in_use = prev_state == 'en uso'
    
    if was_in_use:
        flash('No puedes modificar una herramienta que está en uso.', 'warning')
        return redirect(url_for('tool_unit.list_units', tool_type_id=tool_type.id))

    action = ""
    should_remove_assignment = was_in_use
    
    if prev_state == 'perdida/robada':
        if new_state == 'marcar_como_encontrada':
            unit.state = 'disponible'
            should_remove_assignment = True
            action = 'Unidad marcada como encontrada (ahora disponible)'
        elif new_state == 'confirmar_eliminacion':
            db.session.delete(unit)
            db.session.commit()
            db.session.add(Movement(
                tool_unit_id=unit_id,
                action='Unidad perdida/robada eliminada definitivamente',
                user_id=current_user.id
            ))
            db.session.commit()
            flash('Unidad perdida/robada eliminada.', 'success')
            return redirect(url_for('tool_unit.list_units', tool_type_id=tool_type.id))
        else:
            flash('Solo puedes marcar como encontrada o eliminar una unidad perdida/robada.', 'danger')
            return redirect(url_for('tool_unit.list_units', tool_type_id=tool_type.id))

    elif prev_state == 'en mantenimiento':
        if new_state == 'marcar_como_reparada':
            unit.state = 'disponible'
            should_remove_assignment = True
            action = 'Unidad reparada y marcada como disponible'
        elif new_state == 'marcar_como_irreparable':
            db.session.delete(unit)
            db.session.commit()
            db.session.add(Movement(
                tool_unit_id=unit_id,
                action='Unidad irreparable eliminada del inventario',
                user_id=current_user.id
            ))
            db.session.commit()
            flash('Unidad eliminada por irreparable.', 'success')
            return redirect(url_for('tool_unit.list_units', tool_type_id=tool_type.id))
        else:
            flash('Acción inválida para unidades en mantenimiento.', 'danger')
            return redirect(url_for('tool_unit.list_units', tool_type_id=tool_type.id))

    elif prev_state == 'dañada':
        if new_state == 'en mantenimiento':
            unit.state = 'en mantenimiento'
            should_remove_assignment = True
            action = 'Unidad dañada enviada a mantenimiento'
        elif new_state == 'marcar_como_irreparable':
            db.session.delete(unit)
            db.session.commit()
            db.session.add(Movement(
                tool_unit_id=unit_id,
                action='Unidad dañada irreparable eliminada del inventario',
                user_id=current_user.id
            ))
            db.session.commit()
            flash('Unidad eliminada por irreparable.', 'success')
            return redirect(url_for('tool_unit.list_units', tool_type_id=tool_type.id))
        else:
            flash('Acción inválida para unidades dañadas.', 'danger')
            return redirect(url_for('tool_unit.list_units', tool_type_id=tool_type.id))

    elif prev_state == 'devuelta':
        if new_state == 'confirmar_devolucion':
            unit.state = 'disponible'
            should_remove_assignment = True
            action = 'Devolución confirmada, herramienta disponible nuevamente'
        elif new_state == 'marcar_no_devuelto':
            unit.state = 'perdida/robada'
            should_remove_assignment = True
            action = 'Devolución rechazada, herramienta marcada como perdida/robada'
        else:
            flash('Acción inválida para unidades devueltas.', 'danger')
            return redirect(url_for('tool_unit.list_units', tool_type_id=tool_type.id))
        
    elif prev_state == 'disponible':
        if new_state in ['en mantenimiento', 'dañada', 'perdida/robada']:
            unit.state = new_state
            should_remove_assignment = True
            action = f'Unidad {unit.id} cambiada de {prev_state} a {new_state}'
        else:
            flash('Cambio de estado inválido desde disponible.', 'danger')
            return redirect(url_for('tool_unit.list_units', tool_type_id=tool_type.id))

    else:
        flash('Estado actual no soportado para cambios.', 'danger')
        return redirect(url_for('tool_unit.list_units', tool_type_id=tool_type.id))

    if should_remove_assignment:
        unit.assigned_to_id = None

    db.session.commit()
    
    if action:
        db.session.add(Movement(
            tool_unit_id=unit.id,
            action=action,
            user_id=current_user.id
        ))
        db.session.commit()

    flash(f'Se actualizó el estado de la unidad {unit.id}.', 'success')
    return redirect(url_for('tool_unit.list_units', tool_type_id=tool_type.id))


@tool_unit_bp.route('/units/delete_by_state/<int:tool_type_id>', methods=['POST'])
@login_required
@password_required
@role_required('admin', 'almacenista')
def delete_by_state(tool_type_id):
    state = request.form.get('state')
    tool_type = ToolType.query.get_or_404(tool_type_id)
    if state not in ['dañada', 'perdida/robada']:
        flash('Solo puedes eliminar unidades dañadas o perdidas/robadas.', 'danger')
        return redirect(url_for('tool_unit.list_units', tool_type_id=tool_type.id))

    deleted_units = ToolUnit.query.filter_by(
        tool_type_id=tool_type.id, state=state).all()
    count = len(deleted_units)

    for unit in deleted_units:
        db.session.add(Movement(
            tool_unit_id=unit.id,
            action=f'Unidad eliminada por estado "{state}"',
            user_id=current_user.id
        ))
        db.session.delete(unit)

    db.session.commit()
    flash(f'Se eliminaron {count} unidades con estado "{state}".', 'success')
    return redirect(url_for('tool_unit.list_units', tool_type_id=tool_type.id))


@tool_unit_bp.route('/units/move_damaged_to_maintenance/<int:tool_type_id>', methods=['POST'])
@login_required
@password_required
@role_required('admin', 'almacenista')
def move_damaged_to_maintenance(tool_type_id):
    tool_type = ToolType.query.get_or_404(tool_type_id)
    damaged_units = ToolUnit.query.filter_by(
        tool_type_id=tool_type.id, state='dañada').all()
    count = len(damaged_units)

    for unit in damaged_units:
        unit.state = 'en mantenimiento'
        db.session.add(Movement(
            tool_unit_id=unit.id,
            action='Unidad dañada movida a mantenimiento',
            user_id=current_user.id
        ))

    db.session.commit()
    flash(f'{count} unidades dañadas pasaron a mantenimiento.', 'success')
    return redirect(url_for('tool_unit.list_units', tool_type_id=tool_type.id))
