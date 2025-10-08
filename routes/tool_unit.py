from flask import Blueprint, render_template, request, redirect, url_for, flash
from database import db
from models import ToolType, ToolUnit

tool_unit_bp = Blueprint('tool_unit', __name__)


@tool_unit_bp.route('/tools/<int:tool_id>/units')
def list_units(tool_id):
    tool = ToolType.query.get_or_404(tool_id)
    units = ToolUnit.query.filter_by(tool_type_id=tool_id).all()
    return render_template('units/list.html', tool=tool, units=units)


@tool_unit_bp.route('/units/<int:unit_id>/edit', methods=['GET', 'POST'])
def edit_unit(unit_id):
    unit = ToolUnit.query.get_or_404(unit_id)
    valid_status = ["disponible", "en uso", "dañada", "en mantenimiento", "perdida"]

    if request.method == 'POST':
        status = request.form.get('status')
        if status not in valid_status:
            flash("Estado inválido.", "warning")
            return redirect(url_for('tool_unit.edit_unit', unit_id=unit_id))

        unit.state = status
        db.session.commit()
        flash("Estado de la unidad actualizado correctamente.", "success")
        return redirect(url_for('tool_unit.list_units', tool_id=unit.tool_type_id))

    return render_template('units/edit.html', unit=unit, valid_status=valid_status)


@tool_unit_bp.route('/units/<int:unit_id>/delete', methods=['POST'])
def delete_unit(unit_id):
    unit = ToolUnit.query.get_or_404(unit_id)

    if unit.state != "disponible":
        flash("Solo se pueden eliminar unidades que estén en estado disponible.", "warning")
        return redirect(url_for('tool_unit.list_units', tool_id=unit.tool_type_id))

    tool = ToolType.query.get_or_404(unit.tool_type_id)
    db.session.delete(unit)
    tool.stock_max -= 1
    db.session.commit()
    flash("Unidad eliminada correctamente.", "success")
    return redirect(url_for('tool_unit.list_units', tool_id=tool.id))
