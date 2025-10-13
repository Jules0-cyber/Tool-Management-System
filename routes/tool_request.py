from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required, current_user

from database import db
from models import ToolRequest, ToolRequestDetail, ToolUnit, Movement, ToolType
from utils import role_required, password_required

tool_request_bp = Blueprint('tool_request', __name__, url_prefix='/requests', template_folder='templates')


@tool_request_bp.route('/')
@login_required
@password_required
def list_requests():
    if current_user.role == 'empleado':
        requests = ToolRequest.query.filter_by(employee_id=current_user.id).all()
    elif current_user.role in ['admin', 'almacenista']:
        requests = ToolRequest.query.order_by(ToolRequest.date.desc()).all()
    else:
        abort(403)

    tool_types = ToolType.query.all()
    return render_template('tool_request/index.html', requests=requests, role=current_user.role, tool_types=tool_types)


@tool_request_bp.route('/create', methods=['POST'])
@login_required
@password_required
@role_required('empleado')
def create_request():
    tool_type_id = request.form.get('tool_type_id')
    quantity = int(request.form.get('quantity', 1))

    if not tool_type_id or quantity <= 0:
        flash("Debe seleccionar una herramienta y una cantidad válida.", "warning")
        return redirect(url_for('tool_request.list_requests'))

    new_request = ToolRequest(employee_id=current_user.id, type="prestamo")
    db.session.add(new_request)
    db.session.flush()

    detail = ToolRequestDetail(
        request_id=new_request.id,
        tool_type_id=tool_type_id,
        quantity=quantity
    )
    db.session.add(detail)
    db.session.commit()

    flash("Solicitud enviada correctamente.", "success")
    return redirect(url_for('tool_request.list_requests'))


@tool_request_bp.route('/<int:req_id>/approve', methods=['POST'])
@login_required
@password_required
@role_required('admin', 'almacenista')
def approve_request(req_id):
    req = ToolRequest.query.get_or_404(req_id)
    if req.status != 'pendiente':
        flash("Esta solicitud ya fue procesada.", "info")
        return redirect(url_for('tool_request.list_requests'))

    for d in req.details:
        available_units = ToolUnit.query.filter_by(
            tool_type_id=d.tool_type_id, state='disponible').limit(d.quantity).all()
        if len(available_units) < d.quantity:
            flash(
                f"No hay suficientes unidades disponibles de '{d.tool_type.name}'.", "danger")
            return redirect(url_for('tool_request.list_requests'))

        for unit in available_units:
            unit.state = 'en uso'
            unit.assigned_to_id = req.employee_id
            db.session.add(Movement(
                action="asignación herramienta",
                description=f"Herramienta '{unit.type.name}' asignada a {req.employee.name}",
                tool_unit_id=unit.id,
                user_id=current_user.id
            ))

    req.status = 'aprobada'
    db.session.commit()

    flash("Solicitud aprobada y herramientas asignadas.", "success")
    return redirect(url_for('tool_request.list_requests'))


@tool_request_bp.route('/<int:req_id>/reject', methods=['POST'])
@login_required
@password_required
@role_required('admin', 'almacenista')
def reject_request(req_id):
    req = ToolRequest.query.get_or_404(req_id)
    req.status = 'rechazada'
    db.session.commit()

    flash("Solicitud rechazada.", "info")
    return redirect(url_for('tool_request.list_requests'))


@tool_request_bp.route('/return/<int:unit_id>', methods=['POST'])
@login_required
@password_required
@role_required('empleado')
def return_tool(unit_id):
    unit = ToolUnit.query.get_or_404(unit_id)

    if unit.assigned_to_id != current_user.id:
        flash("No puedes devolver esta herramienta.", "danger")
        return redirect(url_for('tool_unit.my_tools'))

    if unit.state != 'en uso':
        flash("Esta herramienta no puede ser devuelta en su estado actual.", "info")
        return redirect(url_for('tool_unit.my_tools'))

    new_request = ToolRequest(employee_id=current_user.id, type="devolucion") 
    db.session.add(new_request)
    db.session.flush()

    db.session.add(ToolRequestDetail(
        request_id=new_request.id,
        tool_type_id=unit.tool_type_id,
        quantity=1
    ))

    unit.state = 'devuelta'

    db.session.add(Movement(
        action="solicitud devolución",
        description=f"{current_user.name} solicitó la devolución de '{unit.type.name}'.",
        tool_unit_id=unit.id,
        user_id=current_user.id
    ))

    db.session.commit()

    flash("Solicitud de devolución enviada. Espera confirmación del almacén.", "info")
    return redirect(url_for('tool_request.list_requests'))


@tool_request_bp.route('/<int:req_id>/confirm-return', methods=['POST'])
@login_required
@password_required
@role_required('admin', 'almacenista')
def confirm_return(req_id):
    req = ToolRequest.query.get_or_404(req_id)
    
    if req.status != 'pendiente':
        flash("Esta solicitud ya fue procesada.", "warning")
        return redirect(url_for('tool_request.list_requests'))
    
    if req.type != 'devolucion':
        flash("Esta no es una solicitud de devolución.", "warning")
        return redirect(url_for('tool_request.list_requests'))

    units_updated = 0
    for d in req.details:
        units = ToolUnit.query.filter_by(
            tool_type_id=d.tool_type_id,
            assigned_to_id=req.employee_id,
            state='devuelta'
        ).limit(d.quantity).all()
        
        for unit in units:
            unit.state = 'disponible'
            unit.assigned_to_id = None
            units_updated += 1
            
            db.session.add(Movement(
                action="confirmación devolución",
                description=f"Devolución de '{unit.type.name}' confirmada por {current_user.name}. Herramienta disponible nuevamente.",
                tool_unit_id=unit.id,
                user_id=current_user.id
            ))

    if units_updated == 0:
        flash("No se encontraron unidades en estado 'devuelta' para confirmar.", "warning")
        return redirect(url_for('tool_request.list_requests'))

    req.status = 'aprobada'
    db.session.commit()

    flash(f"Devolución confirmada. {units_updated} herramienta(s) disponible(s) nuevamente.", "success")
    return redirect(url_for('tool_request.list_requests'))

@tool_request_bp.route('/<int:req_id>/reject-return', methods=['POST'])
@login_required
@password_required
@role_required('admin', 'almacenista')
def reject_return(req_id):
    req = ToolRequest.query.get_or_404(req_id)
    
    if req.status != 'pendiente':
        flash("Esta solicitud ya fue procesada.", "warning")
        return redirect(url_for('tool_request.list_requests'))
    
    if req.type != 'devolucion':
        flash("Esta no es una solicitud de devolución.", "warning")
        return redirect(url_for('tool_request.list_requests'))

    units_updated = 0
    for d in req.details:
        units = ToolUnit.query.filter_by(
            tool_type_id=d.tool_type_id,
            assigned_to_id=req.employee_id,
            state='devuelta'
        ).limit(d.quantity).all()
        
        for unit in units:
            unit.state = 'perdida/robada'
            unit.assigned_to_id = None
            units_updated += 1
            
            db.session.add(Movement(
                action="rechazo devolución",
                description=f"Devolución rechazada. '{unit.type.name}' marcada como perdida/robada.",
                tool_unit_id=unit.id,
                user_id=current_user.id
            ))

    if units_updated == 0:
        flash("No se encontraron unidades en estado 'devuelta' para rechazar.", "warning")
        return redirect(url_for('tool_request.list_requests'))

    req.status = 'rechazada'
    db.session.commit()

    flash(f"Devolución rechazada. {units_updated} herramienta(s) marcada(s) como perdida/robada.", "danger")
    return redirect(url_for('tool_request.list_requests'))


@tool_request_bp.route('/create-multi', methods=['POST'])
@login_required
@password_required
@role_required('empleado')
def create_multi_request():
    selected = request.form.getlist('selected_tools')

    if not selected:
        flash("Debe seleccionar al menos una herramienta.", "warning")
        return redirect(url_for('tool_type.list_tools'))

    new_request = ToolRequest(employee_id=current_user.id)
    db.session.add(new_request)
    db.session.flush()

    for tool_id in selected:
        qty = int(request.form.get(f'quantity_{tool_id}', 0))
        if qty <= 0:
            continue
        db.session.add(ToolRequestDetail(
            request_id=new_request.id,
            tool_type_id=tool_id,
            quantity=qty
        ))

    db.session.commit()
    flash("Solicitud enviada correctamente.", "success")
    return redirect(url_for('tool_request.list_requests'))


@tool_request_bp.route('/<int:req_id>/cancel', methods=['POST'])
@login_required
@password_required
@role_required('empleado', 'admin', 'almacenista')
def cancel_request(req_id):
    req = ToolRequest.query.get_or_404(req_id)

    if current_user.role == 'empleado' and req.employee_id != current_user.id:
        flash("No puedes cancelar solicitudes de otros usuarios.", "danger")
        return redirect(url_for('tool_request.list_requests'))

    if req.status not in ['pendiente', 'en revisión']:
        flash("No se puede cancelar una solicitud ya procesada.", "warning")
        return redirect(url_for('tool_request.list_requests'))

    req.status = 'cancelada'
    db.session.commit()

    db.session.add(Movement(
        action="cancelación solicitud",
        description=f"Solicitud #{req.id} cancelada por {current_user.name}",
        user_id=current_user.id
    ))
    db.session.commit()

    flash("Solicitud cancelada correctamente.", "success")
    return redirect(url_for('tool_request.list_requests'))
